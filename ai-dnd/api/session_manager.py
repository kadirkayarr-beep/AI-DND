"""In-memory registry for opaque, isolated game sessions."""

from __future__ import annotations

import os
import threading
import uuid
import copy
import hashlib
import itertools
import json
import logging
from dataclasses import dataclass, field
from typing import Any, Callable

import campaign_time
import game
import name_catalog
import character_progression
import incidents.hooks as incident_hooks
from incidents.attempts import SqliteAttemptStore

from api.auth import AuthenticationError, Principal, current_principal
from api.campaign_journal import (
    create_initial_campaign_journal,
    empty_campaign_journal,
)
from api.character_creation import configure_character
from dnd_2024_rules import CharacterCreationError
from api.schemas import CharacterCreateInput
from api.lore_authority import (
    PRODUCTION_REGISTRY,
    PRODUCTION_START_CATALOG,
    bind_campaign,
)
from api.lore_authority.campaign_catalog import (
    CampaignStartCatalog,
    InvalidCampaignStartError,
)
from api.lore_authority.models import CampaignLoreState, EntityType
from api.lore_authority.registry import LoreRegistry
from api.persistence.campaign_models import (
    CampaignCorruptError,
    CampaignError,
    CampaignNotActiveError,
    CampaignNotFoundError,
    CampaignStaleError,
    CampaignStorageError,
    InvalidDeathModeError,
    SaveLanded,
)
from api.persistence.campaign_serializer import restore_stored_campaign
from api.persistence.campaign_validation import serialize_campaign_payload
from api.persistence.campaign_store import (
    MAX_COMBAT_HISTORY_ENTRIES,
    CampaignStore,
)
from api.narrative_memory import (
    empty_narrative_memory,
    validate_narrative_memory,
)
from api.opening_narrative import initialize_campaign_opening
from api.serializers import serialize_session_state
from api.world_metadata import set_session_world_metadata


class UnknownSessionError(LookupError):
    """Raised when an API request refers to a session that is not registered."""


# Transient (non-campaign) sessions keep this many refusals; campaigns persist them all.
# Transient (non-campaign) sessions keep refusals only in process memory and only this many: no restart protection,
# and the oldest are dropped. This is not the durable guarantee campaigns get (see HANDOFF, R08).
MAX_TRANSIENT_REFUSED_ACTIONS = 256
# D-152: abandoned transient sessions and their whole replies no longer stay in memory forever. One owner keeps this
# many transient sessions (the least recently used one is dropped), and a transient session keeps this many whole
# replies; an older reply keeps only its request hash, so its action id is still "applied" and never runs twice.
MAX_TRANSIENT_SESSIONS_PER_OWNER = 16
MAX_TRANSIENT_TURN_RECEIPTS = 256
_logger = logging.getLogger("ai_dnd.api.session_manager")


class TransientReplyDroppedError(CampaignStaleError):
    """D-152: the action was applied, but its whole reply was dropped; a retry is refused, a status read says applied."""


@dataclass
class ManagedSession:
    game_session: Any
    turn_lock: threading.Lock = field(default_factory=threading.Lock)
    campaign_id: str | None = None
    journal: dict[str, Any] = field(default_factory=empty_campaign_journal)
    combat_history: list[dict[str, Any]] = field(default_factory=list)
    narrative_memory: dict[str, Any] = field(default_factory=empty_narrative_memory)
    lore_authority: CampaignLoreState = field(
        default_factory=CampaignLoreState.legacy_unbound
    )
    turn_action_receipts: dict[str, dict[str, Any]] = field(default_factory=dict)
    # Action IDs refused before any effect (written and read under turn_lock). Receipts say "applied";
    # this says "certainly never applied", so a client may close its pending move on it.
    refused_actions: dict[str, dict[str, Any]] = field(default_factory=dict)
    owner_issuer: str = ""
    owner_subject: str = ""
    revoked: bool = False
    usable: bool = True
    # Last-turn undo data only; ownership behavior remains the local contract.
    undo_checkpoint: dict[str, Any] | None = None


class SessionManager:
    """Owns session objects; callers receive records, never client-controlled state.

    Missing-record convention (as in CampaignStore): an unknown session or campaign raises (UnknownSessionError,
    CampaignNotFoundError); an optional audit row (get_turn_action, get_refused_action) is None when absent.
    """

    def __init__(
        self,
        session_factory: Callable[[], Any] | None = None,
        campaign_store: CampaignStore | None = None,
        campaign_start_catalog: CampaignStartCatalog | None = None,
        lore_registry: LoreRegistry | None = None,
    ):
        self._session_factory = session_factory or game.create_session
        self._campaign_store = campaign_store
        self._campaign_start_catalog = (
            campaign_start_catalog or PRODUCTION_START_CATALOG
        )
        self._lore_registry = lore_registry or PRODUCTION_REGISTRY
        self._sessions: dict[str, ManagedSession] = {}
        self._campaign_sessions: dict[str, str] = {}
        self._registry_lock = threading.RLock()

    def _new_session_id_locked(self) -> str:
        session_id = str(uuid.uuid4())
        while session_id in self._sessions:
            session_id = str(uuid.uuid4())
        return session_id

    def _resolve_principal(self, principal: Principal | None = None) -> Principal:
        """Explicit principal, then this request, then a test store binding."""
        resolved = principal if type(principal) is Principal else None
        if resolved is None:
            active = current_principal()
            if type(active) is Principal:
                resolved = active
        store = self._campaign_store
        if resolved is None and store is not None and type(getattr(store, "bound_principal", None)) is Principal:
            resolved = store.bound_principal
        if type(resolved) is not Principal:
            raise AuthenticationError("No server authenticator is configured.")
        return resolved

    @staticmethod
    def _owned_by(record: ManagedSession, principal: Principal) -> bool:
        return (
            record.owner_issuer == principal.issuer
            and record.owner_subject == principal.subject
        )

    @staticmethod
    def _sealed_principal(record: ManagedSession) -> Principal:
        try:
            return Principal(record.owner_issuer, record.owner_subject)
        except (AuthenticationError, ValueError):
            raise AuthenticationError("No server authenticator is configured.") from None

    def create(self, principal: Principal | None = None) -> tuple[str, ManagedSession]:
        owner = self._resolve_principal(principal)
        session = self._session_factory()
        set_session_world_metadata(session)
        with self._registry_lock:
            session_id = self._new_session_id_locked()
            record = ManagedSession(
                game_session=session,
                owner_issuer=owner.issuer,
                owner_subject=owner.subject,
            )
            self._sessions[session_id] = record
            self._drop_idle_transient_sessions_locked(owner)
        return session_id, record

    def _drop_idle_transient_sessions_locked(self, owner: Principal) -> None:
        """D-152: keep this owner's transient sessions within the cap; oldest-used first, never one mid-turn."""
        owned = [
            (sid, record) for sid, record in self._sessions.items()
            if record.campaign_id is None and self._owned_by(record, owner)
        ]
        excess = len(owned) - MAX_TRANSIENT_SESSIONS_PER_OWNER
        for sid, record in owned[:-1]:  # least-recently-used order (see get); the last is the one just created
            if excess <= 0:
                break
            if record.turn_lock.locked():
                continue
            record.revoked = True
            self._sessions.pop(sid, None)
            excess -= 1

    def create_campaign(
        self,
        name: str | None = None,
        character: dict[str, Any] | None = None,
        campaign_start: dict[str, str] | None = None,
        death_mode: str = "PERMADEATH",
        principal: Principal | None = None,
    ) -> tuple[str, str, ManagedSession, dict[str, Any]]:
        """Create and store a new campaign.

        Raises InvalidDeathModeError (bad death mode), CharacterCreationError (bad character),
        InvalidCampaignStartError (unknown start) and other CampaignError subclasses from the store.
        """
        if death_mode not in game.DEATH_MODES:
            raise InvalidDeathModeError("Campaign death mode is invalid.")
        owner = self._resolve_principal(principal)
        store = self._require_campaign_store()
        session = self._session_factory()
        if character is not None:
            try:
                creation = CharacterCreateInput.model_validate(character)
                spec = creation.model_dump(exclude={"starting_level", "level_choices"})
                if creation.mode == "custom" and creation.starting_level > 1:
                    spec.pop("mode")
                    choices = creation.level_choices.model_dump(by_alias=True, exclude_none=True)
                    character_progression.create_at_level(session, spec, creation.starting_level, choices)
                else:
                    configure_character(session, **spec)
            except ValueError as error:
                raise CharacterCreationError(str(error)) from None
        narrative_memory = empty_narrative_memory()
        lore_authority = CampaignLoreState.legacy_unbound()
        if campaign_start is not None:
            try:
                pack, location = self._campaign_start_catalog.resolve(
                    setting_id=campaign_start["setting_id"],
                    region_pack_id=campaign_start["region_pack_id"],
                    region_id=campaign_start["region_id"],
                    starting_location_id=campaign_start["starting_location_id"],
                )
                lore_authority = bind_campaign(
                    lore_authority,
                    setting_profile=pack.setting_id,
                    world_id=pack.world_id,
                    epoch_id=pack.epoch_id,
                    region_id=pack.region_id,
                    starting_location_id=location.entity_id,
                    region_pack_id=pack.region_pack_id,
                    registry=self._lore_registry,
                    owner_approved=True,
                )
                self._install_canonical_start_location(
                    session,
                    location.entity_id,
                )
            except (KeyError, ValueError):
                raise InvalidCampaignStartError(
                    "Campaign start selection is not an installed verified option."
                ) from None
        # Resolve environment and journal only after the selected place is active.
        session.ensure_campaign_clock()
        campaign_id = str(uuid.uuid4())
        campaign_time.seed_start(session.world_state, campaign_id)
        name_catalog.adopt(session.world_state)
        set_session_world_metadata(session)
        journal = create_initial_campaign_journal(
            session.world_state,
            getattr(session, "world_metadata", None),
        )
        initialize_campaign_opening(session, campaign_id)
        session.ensure_campaign_clock()
        session.world_state["campaign_id"] = campaign_id
        import dialogue_runtime
        dialogue_runtime.initialize_new_campaign(session.world_state, os.environ.get("AI_DND_DIALOGUE_MODE"))
        if (
            os.environ.get("AI_DND_EMERGENCE_LIVE") == "1"
            and getattr(lore_authority, "region_pack_id", None) == "fr:pack:the_north:neverwinter:v1"
        ):
            session.world_state.setdefault("flags", {})["emergence_live"] = True
        death_state = session.world_state.setdefault(
            "death_state", game._death_state_defaults()
        )
        death_state["mode"] = death_mode
        campaign_name = name or f"{session.character['name']} — Yeni Macera"
        metadata = store.create_campaign(
            campaign_id,
            campaign_name,
            session,
            journal=journal,
            narrative_memory=narrative_memory,
            lore_authority=lore_authority,
            principal=owner,
        )
        with self._registry_lock:
            session_id = self._new_session_id_locked()
            record = ManagedSession(
                game_session=session,
                campaign_id=campaign_id,
                journal=journal,
                narrative_memory=narrative_memory,
                lore_authority=lore_authority,
                owner_issuer=owner.issuer,
                owner_subject=owner.subject,
            )
            self._sessions[session_id] = record
            self._campaign_sessions[campaign_id] = session_id
        self._attach_death_checkpoint_hooks(record)
        return campaign_id, session_id, record, metadata

    def _attach_death_checkpoint_hooks(self, record: ManagedSession) -> None:
        """Keep campaign-owned state inside Python's Normal-mode checkpoint."""
        session = record.game_session
        session.emergence_store = SqliteAttemptStore(self._require_campaign_store())

        def capture() -> dict[str, Any]:
            return {
                "journal": copy.deepcopy(record.journal),
                "narrative_memory": copy.deepcopy(record.narrative_memory),
                "lore_authority": record.lore_authority.to_dict(),
                "world_metadata": copy.deepcopy(
                    getattr(session, "world_metadata", None)
                ),
            }

        def validate(snapshot: dict[str, Any]):
            if not isinstance(snapshot, dict):
                raise CampaignStorageError(
                    "Campaign death checkpoint is invalid."
                )
            journal = snapshot.get("journal")
            narrative_memory = snapshot.get("narrative_memory")
            lore_authority = snapshot.get("lore_authority")
            if (
                not isinstance(journal, dict)
                or not isinstance(narrative_memory, dict)
                or not isinstance(lore_authority, dict)
            ):
                raise CampaignStorageError(
                    "Campaign death checkpoint is incomplete."
                )
            restored_narrative_memory = validate_narrative_memory(
                narrative_memory
            )
            restored_lore_authority = CampaignLoreState.from_mapping(
                lore_authority
            )
            restored_world_metadata = copy.deepcopy(
                snapshot.get("world_metadata")
            )
            return (copy.deepcopy(journal), restored_narrative_memory,
                    restored_lore_authority, restored_world_metadata)

        def restore(snapshot: dict[str, Any]) -> None:
            journal, restored_narrative_memory, restored_lore_authority, restored_world_metadata = validate(snapshot)
            record.journal = journal
            record.narrative_memory = restored_narrative_memory
            record.lore_authority = restored_lore_authority
            session.world_metadata = restored_world_metadata

        session.death_checkpoint_provider = capture
        session.death_checkpoint_restorer = restore
        session.death_checkpoint_validator = validate

    def _install_canonical_start_location(
        self,
        session: Any,
        entity_id: str,
    ) -> None:
        """Register a verified city in the engine's existing location map."""
        entity = self._lore_registry.entity(entity_id)
        if entity is None or entity.entity_type not in {
            EntityType.CITY,
            EntityType.TOWN,
            EntityType.VILLAGE,
            EntityType.DISTRICT,
            EntityType.LANDMARK,
            EntityType.INN_TAVERN,
            EntityType.TEMPLE,
        }:
            raise InvalidCampaignStartError(
                "Campaign start location is not a verified location entity."
            )
        world_state = getattr(session, "world_state", None)
        if not isinstance(world_state, dict):
            raise InvalidCampaignStartError(
                "The game session does not expose a compatible world state."
            )
        locations = world_state.get("locations")
        if not isinstance(locations, dict):
            raise InvalidCampaignStartError(
                "The game session location registry is invalid."
            )

        engine_location_types = {
            EntityType.CITY: "city",
            EntityType.TOWN: "town",
            EntityType.VILLAGE: "village",
            EntityType.DISTRICT: "city",
            EntityType.LANDMARK: "landmark",
            EntityType.INN_TAVERN: "tavern",
            EntityType.TEMPLE: "temple",
        }
        canonical_location = {
            "id": entity.entity_id,
            "name": entity.canonical_name,
            "type": engine_location_types[entity.entity_type],
            "aliases": list(entity.aliases),
            "description": "",
        }
        existing = locations.get(entity.entity_id)
        if existing is not None and existing != canonical_location:
            raise InvalidCampaignStartError(
                "The engine location conflicts with the verified catalog."
            )
        locations[entity.entity_id] = canonical_location
        world_state["location"] = entity.entity_id
        # D-303: the start place (the portrait check reads its settlement).
        world_state.setdefault("flags", {})["starting_settlement_id"] = entity.entity_id

    def get(self, session_id: str, principal: Principal | None = None) -> ManagedSession:
        """Look a session up for its owner. Not a pure read (D-152, intentional).

        A hit moves the session to the most recently used end of ``_sessions``. If its campaign was deleted, the
        session is revoked and dropped from ``_sessions`` and ``_campaign_sessions``, and ``UnknownSessionError`` is
        raised, as for an unknown, revoked or foreign session.
        """
        owner = self._resolve_principal(principal)
        with self._registry_lock:
            record = self._sessions.get(session_id)
            if record is not None and self._owned_by(record, owner):
                self._sessions[session_id] = self._sessions.pop(session_id)  # D-152: most recently used goes last
        if record is None or record.revoked or not self._owned_by(record, owner):
            raise UnknownSessionError(session_id)
        if record.campaign_id is not None and not self._require_campaign_store().campaign_exists(
            record.campaign_id, principal=owner
        ):
            record.revoked = True
            with self._registry_lock:
                self._sessions.pop(session_id, None)
                if self._campaign_sessions.get(record.campaign_id) == session_id:
                    self._campaign_sessions.pop(record.campaign_id, None)
            raise UnknownSessionError(session_id)
        return record

    def delete_campaign(
        self,
        campaign_id: str,
        principal: Principal | None = None,
    ) -> dict[str, Any]:
        owner = self._resolve_principal(principal)
        store = self._require_campaign_store()
        with self._registry_lock:
            records = [(sid, r) for sid, r in self._sessions.items()
                       if r.campaign_id == campaign_id and self._owned_by(r, owner)]
        # A campaign has one active session in this manager. Never hold registry
        # lock while waiting for a turn; turn paths may themselves consult it.
        from contextlib import ExitStack
        with ExitStack() as locks:
            for _, record in sorted(records):
                locks.enter_context(record.turn_lock)
            deleted = store.delete_campaign(campaign_id, principal=owner)
            if deleted:
                with self._registry_lock:
                    for sid, record in records:
                        record.revoked = True
                        self._sessions.pop(sid, None)
                    self._campaign_sessions.pop(campaign_id, None)
        return {"campaign_id": campaign_id, "deleted": deleted}

    def list_campaigns(self, principal: Principal | None = None) -> list[dict[str, Any]]:
        return self._require_campaign_store().list_campaigns(principal=self._resolve_principal(principal))

    def get_campaign_detail(self, campaign_id: str) -> dict[str, Any]:
        stored = self._require_campaign_store().get_campaign(campaign_id)
        session = self._session_factory()
        journal = restore_stored_campaign(session, stored)
        return {
            "campaign": stored.metadata,
            "state": serialize_session_state(
                session,
                journal,
                CampaignLoreState.from_mapping(stored.payload.get("lore_authority")),
            ),
            "history": stored.history,
            "combat_history": stored.combat_history,
        }

    def resume_campaign(
        self,
        campaign_id: str,
        principal: Principal | None = None,
    ) -> tuple[
        str,
        ManagedSession,
        dict[str, Any],
        list[dict[str, str]],
        dict[str, Any],
    ]:
        owner = self._resolve_principal(principal)
        store = self._require_campaign_store()

        with self._registry_lock:
            active_id = self._campaign_sessions.get(campaign_id)
            record = self._sessions.get(active_id) if active_id else None
            if record is not None and (record.revoked or not self._owned_by(record, owner)):
                record = None
                active_id = None
        if record is None:
            stored = store.get_campaign(campaign_id, principal=owner)
            session = self._session_factory()
            journal = restore_stored_campaign(session, stored)
            lore_authority = CampaignLoreState.from_mapping(
                stored.payload.get("lore_authority")
            )
            with self._registry_lock:
                active_id = self._campaign_sessions.get(campaign_id)
                record = self._sessions.get(active_id) if active_id else None
                if record is None:
                    session_id = self._new_session_id_locked()
                    record = ManagedSession(
                        game_session=session,
                        campaign_id=campaign_id,
                        journal=journal,
                        narrative_memory=validate_narrative_memory(
                            stored.payload.get(
                                "narrative_memory",
                                empty_narrative_memory(),
                            )
                        ),
                        lore_authority=lore_authority,
                        owner_issuer=owner.issuer,
                        owner_subject=owner.subject,
                    )
                    self._sessions[session_id] = record
                    self._campaign_sessions[campaign_id] = session_id
                else:
                    session_id = active_id
        else:
            session_id = active_id

        if session_id is None or record is None:
            raise CampaignStorageError("Campaign runtime could not be created.")
        saved_campaign_id = record.game_session.world_state.get("campaign_id")
        if saved_campaign_id not in (None, campaign_id):
            raise CampaignStorageError(
                "Campaign engine state belongs to another campaign."
            )
        record.game_session.world_state["campaign_id"] = campaign_id
        record.game_session.world_state.setdefault(
            "death_state", game._death_state_defaults()
        )
        self._attach_death_checkpoint_hooks(record)
        with record.turn_lock:
            if not record.usable:
                raise CampaignNotActiveError("Campaign session is closed after failed restoration.")
            stored = store.get_campaign(campaign_id, principal=owner)
            if getattr(record.game_session, "_campaign_persistence_version", None) != (
                campaign_id, stored.metadata["revision"]
            ):
                # Explicit resume replaces a stale cache with accepted durable truth.
                record.journal = restore_stored_campaign(record.game_session, stored)
                record.turn_action_receipts.clear()
            engine_version = stored.payload.get("engine_save", {}).get("version")
            # Versions 1–5 stay as stored. A v3 campaign is not rewritten as v4
            # merely because the current default for a new campaign is v4.
            needs_migration = (
                engine_version not in game._SUPPORTED_SAVE_VERSIONS
                or "campaign_id"
                not in stored.payload.get("engine_save", {})
                .get("world_state", {})
                or "death_state"
                not in stored.payload.get("engine_save", {})
                .get("world_state", {})
                or
                "world_metadata" not in stored.payload
                or "journal" not in stored.payload
                or "narrative_memory" not in stored.payload
                or "lore_authority" not in stored.payload
            )
            record.lore_authority = CampaignLoreState.from_mapping(
                stored.payload.get("lore_authority")
            )
            record.narrative_memory = validate_narrative_memory(
                stored.payload.get(
                    "narrative_memory",
                    empty_narrative_memory(),
                )
            )
            if needs_migration:
                if "world_metadata" not in stored.payload:
                    set_session_world_metadata(
                        record.game_session,
                        getattr(record.game_session, "world_metadata", None),
                    )
                if "journal" not in stored.payload:
                    record.journal = empty_campaign_journal()
                if "narrative_memory" not in stored.payload:
                    record.narrative_memory = empty_narrative_memory()
                store.save_campaign(
                    campaign_id,
                    record.game_session,
                    journal=record.journal,
                    narrative_memory=record.narrative_memory,
                    lore_authority=record.lore_authority,
                    principal=owner,
                )
                stored = store.get_campaign(campaign_id, principal=owner)
            metadata = store.mark_played(campaign_id, principal=owner)
            state = serialize_session_state(
                record.game_session,
                record.journal,
                record.lore_authority,
            )
            record.combat_history = copy.deepcopy(stored.combat_history)
        return session_id, record, metadata, stored.history, state

    def save_campaign(
        self,
        campaign_id: str,
        principal: Principal | None = None,
    ) -> dict[str, Any]:
        owner = self._resolve_principal(principal)
        store = self._require_campaign_store()
        with self._registry_lock:
            session_id = self._campaign_sessions.get(campaign_id)
            record = self._sessions.get(session_id) if session_id else None
        if record is not None and not self._owned_by(record, owner):
            raise CampaignNotFoundError("Campaign not found.")
        if record is None:
            # Only the owner of a stored campaign may learn that it is inactive;
            # a stranger and an unknown id get the same "not found".
            store.get_campaign(campaign_id, principal=owner)
            raise CampaignNotActiveError("Campaign has no active session.")
        with record.turn_lock:
            if not record.usable:
                raise CampaignNotActiveError("Campaign session is closed after failed restoration.")
            set_session_world_metadata(
                record.game_session,
                getattr(record.game_session, "world_metadata", None),
            )
            return store.save_campaign(
                campaign_id,
                record.game_session,
                journal=record.journal,
                narrative_memory=record.narrative_memory,
                lore_authority=record.lore_authority,
                principal=owner,
            )

    def save_campaign_locked(
        self, record: ManagedSession, turn_action_receipt: dict[str, Any] | None = None,
        turn_entry: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Persist a campaign when the caller already holds its turn lock."""
        if record.campaign_id is None:
            raise CampaignNotActiveError("Campaign has no active session.")
        set_session_world_metadata(
            record.game_session,
            getattr(record.game_session, "world_metadata", None),
        )
        return self._require_campaign_store().save_campaign(
            record.campaign_id,
            record.game_session,
            turn_entry=turn_entry,
            journal=record.journal,
            narrative_memory=record.narrative_memory,
            lore_authority=record.lore_authority,
            turn_action_receipt=turn_action_receipt,
            principal=self._sealed_principal(record),
        )

    def campaign_save_landed(self, record: ManagedSession, token_before: Any) -> SaveLanded:
        """After a campaign save raised: did it commit exactly what the live record holds? Caller holds the turn lock.

        NOT_LANDED: storage is still on the revision the save started from, so nothing landed and a rollback is safe.
        LANDED: the revision moved one step and holds this record's own payload; the session's revision token is moved
        there, because the live game already is the committed state. UNKNOWN: it cannot be told, so nobody may guess.
        """
        try:
            if (record.campaign_id is None or not isinstance(token_before, tuple) or len(token_before) != 2
                    or token_before[0] != record.campaign_id or type(token_before[1]) is not int):
                return SaveLanded.UNKNOWN
            stored = self._require_campaign_store().get_campaign(
                record.campaign_id, principal=self._sealed_principal(record),
            )
            revision = int(stored.metadata["revision"])
            if revision == token_before[1]:
                return SaveLanded.NOT_LANDED
            if revision != token_before[1] + 1:
                return SaveLanded.UNKNOWN
            candidate = json.loads(json.dumps(
                serialize_campaign_payload(
                    record.game_session, record.journal, record.narrative_memory, record.lore_authority,
                ),
                ensure_ascii=False, allow_nan=False,
            ))
            if candidate != stored.payload:
                return SaveLanded.UNKNOWN
            record.game_session._campaign_persistence_version = (record.campaign_id, revision)
            return SaveLanded.LANDED
        except CampaignError:
            return SaveLanded.UNKNOWN
        except Exception:
            _logger.error("Could not tell whether the failed campaign save landed; answering unknown.", exc_info=True)
            return SaveLanded.UNKNOWN

    def autosave_turn(
        self,
        record: ManagedSession,
        player_message: str,
        narration: str,
        combat_history_entry: dict[str, Any] | None = None,
        narrative_memory: dict[str, Any] | None = None,
        turn_action_receipt: dict[str, Any] | None = None,
        narration_source: str | None = None,
    ) -> dict[str, Any] | None:
        """Persist a successful turn; caller holds record.turn_lock.

        Accepted receipts are detached from caller-owned input: transient
        sessions retain a deep copy and campaigns store serialized response data.
        """
        if record.revoked:
            raise CampaignNotFoundError("Campaign session has been revoked.")
        candidate_memory = validate_narrative_memory(
            narrative_memory
            if narrative_memory is not None
            else record.narrative_memory
        )
        if record.campaign_id is None:
            # D-127: the same rule the campaign store applies inside its commit: a refused id never gains a receipt.
            if turn_action_receipt is not None and turn_action_receipt["action_id"] in record.refused_actions:
                raise CampaignStaleError("This action was already refused and can no longer be applied.")
            record.narrative_memory = candidate_memory
            self._remember_combat_entry(record, combat_history_entry)
            if turn_action_receipt is not None:
                record.turn_action_receipts[
                    turn_action_receipt["action_id"]
                ] = copy.deepcopy(turn_action_receipt)
                # D-152: receipts are kept in arrival order and replies are dropped oldest first, so the reply that
                # just fell out of the newest MAX_TRANSIENT_TURN_RECEIPTS sits at this position.
                position = len(record.turn_action_receipts) - MAX_TRANSIENT_TURN_RECEIPTS - 1
                if position >= 0:
                    old_id = next(itertools.islice(record.turn_action_receipts, position, None))
                    old = record.turn_action_receipts[old_id]
                    if isinstance(old, dict) and "response" in old:
                        record.turn_action_receipts[old_id] = {
                            "request_hash": old.get("request_hash"), "response_dropped": True,
                        }
            return None
        set_session_world_metadata(
            record.game_session,
            getattr(record.game_session, "world_metadata", None),
        )
        if turn_action_receipt is not None:
            # R04: the state side of the commit bundle is projected from the live session NOW, at commit time, so a
            # receipt built earlier that no longer describes this session is caught inside the transaction.
            from api.serializers import serialize_session_state

            turn_action_receipt = {
                **turn_action_receipt,
                "public_state": serialize_session_state(record.game_session, record.journal, record.lore_authority),
            }
        metadata = self._require_campaign_store().save_campaign(
            record.campaign_id,
            record.game_session,
            turn_entry={
                "player_message": player_message,
                "narration": narration,
                # Who wrote the narration (engine telemetry); None is "not recorded". Never part of the history row.
                **({"narration_source": narration_source} if narration_source is not None else {}),
            },
            journal=record.journal,
            combat_history_entry=combat_history_entry,
            narrative_memory=candidate_memory,
            lore_authority=record.lore_authority,
            turn_action_receipt=turn_action_receipt,
            emergence_attempt=incident_hooks.take_pending(record.game_session),
            principal=self._sealed_principal(record),
        )
        record.narrative_memory = candidate_memory
        self._remember_combat_entry(record, combat_history_entry)
        return metadata

    def adopt_committed_turn(
        self,
        record: ManagedSession,
        narrative_memory: dict[str, Any] | None,
        combat_history_entry: dict[str, Any] | None,
    ) -> None:
        """The save committed but its acknowledgement was lost: bring the live record to what was stored.

        Mirrors the tail of autosave_turn, which a raised error skipped. Caller holds record.turn_lock.
        """
        record.narrative_memory = validate_narrative_memory(
            narrative_memory if narrative_memory is not None else record.narrative_memory
        )
        self._remember_combat_entry(record, combat_history_entry)

    def get_turn_action(
        self,
        record: ManagedSession,
        action_id: str,
    ) -> dict[str, Any] | None:
        """Return a caller-owned receipt copy inside its session or campaign scope.

        Persisted lookups decode fresh JSON; transient lookups deep-copy the
        retained receipt so edits to nested response resources cannot alter replay.
        """
        if record.campaign_id is not None:
            receipt = self._require_campaign_store().get_turn_action(
                record.campaign_id,
                action_id,
                principal=self._sealed_principal(record),
            )
            if receipt is not None:
                return receipt
            # Pre-hardening event outcomes stored their structured identity in
            # the canonical journal, not the SQL receipt table. Reserve those IDs
            # without fabricating a historical response or historical prose.
            for event in reversed(record.journal.get("notable_events", [])):
                prior = event.get("event_result")
                if not isinstance(prior, dict) or prior.get("action_id") != action_id:
                    continue
                if event.get("event_type") != "ambient_event_outcome" or not all(
                    isinstance(prior.get(key), str) for key in ("event_instance_id", "action")
                ):
                    raise CampaignStorageError("Legacy action identity cannot be verified safely.")
                request_hash = hashlib.sha256(json.dumps(
                    {"command": "ambient_event", "event_instance_id": prior["event_instance_id"],
                     "action": prior["action"]},
                    sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                ).encode("utf-8")).hexdigest()
                return {"request_hash": request_hash, "legacy_ambient_result": {
                    "transition_id": prior.get("transition_id"),
                    "canonical_event_id": event.get("event_id"),
                }}
            return None
        if action_id not in record.turn_action_receipts:
            return None
        receipt = record.turn_action_receipts[action_id]
        if isinstance(receipt, dict) and receipt.get("response_dropped") is True:
            # D-152: applied long ago and its reply is no longer kept; refuse rather than run it a second time.
            raise TransientReplyDroppedError("This action was already applied; its reply is no longer kept.")
        # A retained but damaged receipt still reserves its action ID. Reject
        # before callers compare hashes or execute mechanics; never repair it.
        if (
            not isinstance(receipt, dict)
            or not isinstance(receipt.get("request_hash"), str)
            or len(receipt["request_hash"]) != 64
            or any(char not in "0123456789abcdef" for char in receipt["request_hash"])
            or not isinstance(receipt.get("response"), dict)
        ):
            raise CampaignCorruptError("Campaign action receipt is invalid.")
        return copy.deepcopy(receipt)

    def get_refused_action(self, record: ManagedSession, action_id: str) -> dict[str, Any] | None:
        """Terminal pre-commit refusal for this action, durable for campaigns and per-session otherwise."""
        if record.campaign_id is not None:
            return self._require_campaign_store().get_refused_action(
                record.campaign_id, action_id, principal=self._sealed_principal(record),
            )
        return copy.deepcopy(record.refused_actions.get(action_id))

    def record_refused_action(
        self,
        record: ManagedSession,
        action_id: str,
        request_hash: str,
        status_code: int,
        detail: dict[str, Any],
    ) -> bool:
        """True only when the refusal is durably recorded (campaign) or retained for the transient session."""
        if record.campaign_id is not None:
            return self._require_campaign_store().record_refused_action(
                record.campaign_id, action_id, request_hash, status_code, detail,
                principal=self._sealed_principal(record),
            )
        if action_id in record.turn_action_receipts:
            return False  # a receipt always wins, as in the campaign store
        record.refused_actions[action_id] = {
            "request_hash": request_hash, "status_code": status_code, "detail": detail,
        }
        while len(record.refused_actions) > MAX_TRANSIENT_REFUSED_ACTIONS:
            # A refusal the player asked for (abandon, wildcard hash) is evicted only when nothing else is left to drop.
            victim = next(
                (key for key, value in record.refused_actions.items() if value["request_hash"] != "0" * 64),
                next(iter(record.refused_actions)),
            )
            record.refused_actions.pop(victim)
        return True

    # --- action intents: one open action per campaign (persisted for campaigns, not tracked for transient sessions) ---
    def claim_action_intent(self, record: ManagedSession, action_id: str, request_hash: str) -> dict[str, Any]:
        if record.campaign_id is None:
            return {"outcome": "claimed"}
        return self._require_campaign_store().claim_action_intent(
            record.campaign_id, action_id, request_hash, principal=self._sealed_principal(record),
            session=record.game_session,  # the server-held session, never a client token
        )

    def unresolved_action(self, record: ManagedSession) -> dict[str, Any] | None:
        if record.campaign_id is None:
            return None
        return self._require_campaign_store().unresolved_action(
            record.campaign_id, principal=self._sealed_principal(record),
        )

    def action_state(self, record: ManagedSession, action_id: str) -> str:
        if record.campaign_id is not None:
            return self._require_campaign_store().action_state(
                record.campaign_id, action_id, principal=self._sealed_principal(record),
            )
        if action_id in record.turn_action_receipts:
            return "applied"
        return "not_applied" if action_id in record.refused_actions else "unknown"

    def abandon_action(self, record: ManagedSession, action_id: str) -> dict[str, Any]:
        """Close an action id for good; call with the session turn lock held."""
        if record.campaign_id is not None:
            return self._require_campaign_store().abandon_action(
                record.campaign_id, action_id, principal=self._sealed_principal(record),
            )
        if action_id in record.turn_action_receipts:
            return {"state": "applied"}
        detail = {"code": "action_abandoned", "message": "This action was closed by the player and was not applied.",
                  "not_applied": True}
        self.record_refused_action(record, action_id, "0" * 64, 409, detail)
        return {"state": "not_applied", "status_code": 409, "detail": detail}

    def assert_current(self, record: ManagedSession) -> None:
        if record.revoked:
            raise CampaignNotFoundError("Campaign session has been revoked.")
        if record.campaign_id is not None:
            self._require_campaign_store().assert_current(
                record.campaign_id,
                record.game_session,
                principal=self._sealed_principal(record),
            )

    @staticmethod
    def _remember_combat_entry(
        record: ManagedSession,
        entry: dict[str, Any] | None,
    ) -> None:
        if entry is None:
            return
        if any(
            existing.get("event_id") == entry["event_id"]
            for existing in record.combat_history
        ):
            return
        record.combat_history = (
            [*record.combat_history, copy.deepcopy(entry)]
        )[-MAX_COMBAT_HISTORY_ENTRIES:]

    def _require_campaign_store(self) -> CampaignStore:
        if self._campaign_store is None:
            raise CampaignStorageError("Campaign persistence is unavailable.")
        return self._campaign_store
