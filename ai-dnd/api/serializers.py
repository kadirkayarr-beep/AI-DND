"""Explicit, JSON-safe projections of canonical engine state."""

from __future__ import annotations

import copy
import equipment_economy
import os
import uuid
from collections.abc import Mapping
from typing import Any

import game
import character_progression
import sorcery_points
import spell_concentration
import spell_scope
import barbarian_rage
import fighter_features
import paladin_features
import rogue_features
import monk_features
import hit_dice
import living_world
import campaign_time
import scheduled_events
import timed_gameplay
import exploration
import exits
import interaction_adventure
import adventure.projection as adventure_projection
import quest_log
import talk_mode
import incidents.projection as incident_projection
from pydantic import ValidationError
from api.schemas import (
    CombatHistoryEntry,
    CombatStateProjection,
    CombatTurnResult,
    DeathStateProjection,
    SkillCheckResult,
)
from api.world_metadata import world_metadata_for_state
from api.campaign_journal import empty_campaign_journal
from api.lore_authority import PRODUCTION_REGISTRY, read_player_knowledge


_PLAYER_FIELDS = (
    "name",
    "race",
    "species",
    "giant_ancestry",
    "species_trait_state",
    "temporary_hit_points",
    "speed_ft",
    "class",
    "background",
    "alignment",
    "origin",
    "appearance",
    "personality",
    "backstory",
    "strength",
    "dexterity",
    "constitution",
    "intelligence",
    "wisdom",
    "charisma",
    "proficient_skills",
    "expertise_skills",
    "origin_feat",
    "species_bonus_feat",
    "species_bonus_skills",
    "origin_feats",
    "level",
    "progression_level",
    "metamagic",
    "subclass_id",
    "proficiency_bonus",
    "max_hp",
    "current_hp",
    "armor_class",
    "cantrips",
    "spells",
    "spell_slots_remaining",
    "xp",
)
_NPC_FIELDS = (
    "id",
    "name",
    "role",
    "location",
    "appearance",
    "relationship",
    "tags",
    "shop_id",
    "max_hp",
    "current_hp",
    "armor_class",
    "combat_status",
)
# GameNpc requires these keys but lets them be null: an NPC without one sends null, not a missing key (D-143).
_NPC_NULLABLE_REQUIRED_FIELDS = (
    "appearance",
    "relationship",
    "max_hp",
    "current_hp",
    "armor_class",
    "combat_status",
)
_SHOP_FIELDS = (
    "id",
    "name",
    "description",
    "location",
    "tags",
    "shopkeeper_id",
)
_FEATURE_FIELDS = ("id", "location", "name", "description")
_DOOR_FIELDS = (
    "id",
    "name",
    "location",
    "description",
    "open",
    "locked",
    "broken",
)
_LOCATION_FIELDS = (
    "id", "name", "type", "description", "parent_location_id", "exit_location_id"
)
_COMBAT_COPIED_FIELDS = (
    "action",
    "status",
    "success",
    "outcome",
    "actor",
    "actor_name",
    "target",
    "target_id",
    "target_name",
    "weapon",
    "attack_roll",
    "attack_bonus",
    "attack_total",
    "target_ac",
    "critical",
    "damage",
    "target_hp_before",
    "target_hp_after",
    "target_status",
    "damage_type",
    "attack_rolls",
    "disadvantage",
    "hp_damage",
    "temporary_hp_before",
    "temporary_hp_absorbed",
    "temporary_hp_after",
    "species_effects",
    "action_id",
    "resolution_id",
    "critical_state",
    "resolution",
    "death_save",
    "death_resolution",
    "concentration_check",
    "save_roll",
    "save_dc",
)
# Read off the roll the engine made (`_roll_fields`), never copied raw: the engine's damage entries are dicts.
_COMBAT_DERIVED_FIELDS = ("attack_roll_mode", "damage_rolls", "damage_modifier", "damage_adjustments", "save_total")
_COMBAT_ATTACK_FIELDS = (*_COMBAT_COPIED_FIELDS, *_COMBAT_DERIVED_FIELDS)
_COMBAT_TURN_EXTRA_FIELDS = (
    "combat_id",
    "combat_status",
    "round",
    "current_turn_index",
    "spell",
    "casting_ability",
    "attack_or_save",
    "healing",
    "heal_source",
    "slot_spent",
    "combat_started",
    "combat_ended",
    "end_reason",
    "current_actor_id",
    "turn_owner",
    "economy_steps",
)
_COMBAT_TURN_FIELDS = (*_COMBAT_ATTACK_FIELDS, *_COMBAT_TURN_EXTRA_FIELDS)


def _conversation_projection(world: Mapping[str, Any]) -> dict[str, Any]:
    npc = talk_mode.current(world)
    projected = living_world.public_npc_projection(dict(npc)) if npc is not None else None
    if projected is None:
        return {"active": False, "interlocutor": None}
    return {
        "active": True,
        "interlocutor": {
            "id": projected.get("id"),
            "name": projected.get("name"),
            "role": projected.get("role") or None,
        },
    }


class SkillCheckResultSerializationError(ValueError):
    """Raised when a canonical engine skill-check result fails validation."""


class CombatResultSerializationError(ValueError):
    """Raised when a canonical engine combat result fails validation."""


def _project_fields(value: Any, fields: tuple[str, ...]) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        return {}
    return {
        field: copy.deepcopy(value[field])
        for field in fields
        if field in value
    }


_LIVE_SPELL_PROJECTION_FIELDS = ("cantrips", "spells", "spell_slots_remaining")


def _validated_live_spell_field(field: str, value: Any) -> Any:
    """Return a detached copy when one allowlisted spell field matches the save contract."""
    import spells

    probe = spells.empty_spell_state()
    probe[field] = copy.deepcopy(value)
    try:
        spells.validate_saved_spell_fields(probe)
    except (TypeError, ValueError):
        return None
    return probe[field]


def _overlay_live_spell_fields(
    character: dict[str, Any],
    session: Any,
    saved_player: Mapping[str, Any],
) -> None:
    """Show live spell state when a v3 snapshot omits those fields.

    Fields already stored on a v4 or v5 snapshot stay as saved. Invalid live
    values are left out. No other character keys are copied.
    """
    live = getattr(session, "character", None)
    if not isinstance(live, Mapping):
        return
    for field in _LIVE_SPELL_PROJECTION_FIELDS:
        if field in saved_player or field not in live:
            continue
        if field == "spell_slots_remaining":
            import game
            try:
                game._validate_saved_multilevel_slots(live, getattr(session, "world_state", {}))
            except (TypeError, ValueError):
                continue  # syntax alone must not expose unearned expanded slots
        accepted = _validated_live_spell_field(field, live[field])
        if accepted is None:
            continue
        character[field] = accepted


def _project_list(value: Any, fields: tuple[str, ...]) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        return []
    return [
        projected
        for item in value
        if (projected := _project_fields(item, fields))
    ]


_UNKNOWN_COMBATANT_NAME = "Yakındaki kişi"


def _public_combat_name(identity: Any, fallback: Any, world_state: Any) -> Any:
    if identity == "player":
        return fallback
    if not isinstance(identity, str) or not isinstance(world_state, Mapping):
        return fallback
    npc = next((
        item for item in world_state.get("npcs", [])
        if isinstance(item, Mapping) and item.get("id") == identity
    ), None)
    if npc is None:
        # W01: an id that is no longer in the world cannot prove the player knows the name; fail closed.
        return _UNKNOWN_COMBATANT_NAME
    return living_world.public_npc_name(npc)


def _sanitize_combat_names(projected: dict[str, Any], world_state: Any) -> dict[str, Any]:
    if not isinstance(projected, dict):
        return projected
    for value in projected.values():
        if isinstance(value, dict):
            _sanitize_combat_names(value, world_state)
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    _sanitize_combat_names(item, world_state)
    actor_id = projected.get("actor_id") or projected.get("actor")
    target_id = projected.get("target_id") or projected.get("target")
    if "actor_name" in projected:
        projected["actor_name"] = _public_combat_name(actor_id, projected.get("actor_name"), world_state)
    if "target_name" in projected:
        projected["target_name"] = _public_combat_name(target_id, projected.get("target_name"), world_state)
    return projected


def _roll_fields(source: Mapping[str, Any]) -> dict[str, Any]:
    """What the attack, its damage dice and its save already show, read from the roll the engine made.

    Nothing is rolled or saved here. The damage modifier is the engine's own raw damage less the dice it rolled.
    """
    fields: dict[str, Any] = {}
    resolution = source.get("resolution")
    if isinstance(resolution, Mapping):
        if resolution.get("resolution_type") == "attack_roll":
            advantage, disadvantage = resolution.get("advantage") is True, resolution.get("disadvantage") is True
            fields["attack_roll_mode"] = ("advantage" if advantage and not disadvantage
                                          else "disadvantage" if disadvantage and not advantage else "normal")
        elif resolution.get("resolution_type") == "saving_throw" and type(resolution.get("selected_roll")) is int:
            fields.update(save_roll=resolution["selected_roll"], save_total=resolution.get("total"),
                          save_dc=resolution.get("dc"))
    dice = [roll for entry in source.get("damage_rolls") or [] if isinstance(entry, Mapping)
            for roll in (entry.get("rolls") or entry.get("raw_rolls") or []) if type(roll) is int]
    if dice:
        fields["damage_rolls"] = dice
        if type(source.get("raw_damage")) is int:
            fields["damage_modifier"] = source["raw_damage"] - sum(dice)
        # Why the dice add up to more or less than the damage: the reasons the engine itself recorded per damage type.
        instances = [i for i in source.get("damage_instances") or [] if isinstance(i, Mapping)]
        reasons = [name for name, flag in (("flat_reduction", "flat_reduction"), ("immunity", "immunity_applied"),
                                           ("resistance", "resistance_applied"), ("vulnerability", "vulnerability_applied"))
                   if any(i.get(flag) for i in instances)]
        if reasons:
            fields["damage_adjustments"] = reasons
    return fields


def _overlay_rolls(shown: Any, source: Any) -> None:
    """Put the dice of one engine attack onto the detached copy of it (the engine's own result is never touched)."""
    if isinstance(shown, dict) and isinstance(source, Mapping):
        shown.update(_roll_fields(source))
        _overlay_rolls(shown.get("cleave_attack"), source.get("cleave_attack"))


def _overlay_step_rolls(shown_steps: Any, source_steps: Any) -> None:
    """A turn made of action-economy steps carries its attacks inside the steps: the player's own, a readied
    reaction's, and the blows that land when the turn ends."""
    if not isinstance(shown_steps, list) or not isinstance(source_steps, list):
        return
    for shown, source in zip(shown_steps, source_steps, strict=False):
        if not isinstance(shown, dict) or not isinstance(source, Mapping):
            continue
        key = {"attack": "result", "react": "response"}.get(str(source.get("kind")))
        if key:
            _overlay_rolls(shown.get(key), source.get(key))
        # The monk's button strikes (martial arts, flurry of blows) keep the attack one level down: `result.attack`.
        if isinstance(shown.get("result"), dict) and isinstance(source.get("result"), Mapping):
            _overlay_rolls(shown["result"].get("attack"), source["result"].get("attack"))
        if isinstance(shown.get("enemy_actions"), list) and isinstance(source.get("enemy_actions"), list):
            for shown_blow, blow in zip(shown["enemy_actions"], source["enemy_actions"], strict=False):
                _overlay_rolls(shown_blow, blow)


def _spell_save_total(action_result: Mapping[str, Any]) -> dict[str, Any]:
    """A saving-throw spell shows the total of the save its step rolled (the roll and DC already ride on the turn).

    The turn's own roll and DC come from the first spell step (`action_economy.event_fields`), so the total is read from
    that same step, and only when it belongs to the roll and DC the turn shows.
    """
    magic = next((step.get("result") for step in action_result.get("economy_steps") or []
                  if isinstance(step, Mapping) and step.get("kind") == "magic"), None)
    if not isinstance(magic, Mapping):
        return {}
    resolution = magic.get("resolution")
    if (isinstance(resolution, Mapping) and magic.get("attack_or_save") == "save"
            and resolution.get("resolution_type") == "saving_throw" and type(resolution.get("total")) is int
            and resolution.get("selected_roll") == magic.get("save_roll")
            and resolution.get("dc") == magic.get("spell_save_dc")):
        return {"save_total": resolution["total"]}
    return {}


def serialize_combat_result(action_result: Any, session: Any = None) -> dict[str, Any] | None:
    """Expose only Python-owned combat outcome fields to the browser."""
    if not isinstance(action_result, Mapping) or action_result.get("action") not in {
        "attack",
        "cast",
        "death_save",
        "action_economy",
    }:
        return None
    if not action_result.get("combat_started") and not action_result.get("enemy_actions") and action_result.get("outcome") in {
        "invalid_target", "no_target", "no_weapon", "out_of_turn", "target_mismatch",
        "ambiguous_target", "missing_target", "attack_negated",
    }:
        return None  # Rejection/clarification is not a canonical combat result.

    world_state = getattr(session, "world_state", None)
    projected = _sanitize_combat_names(
        _project_fields(action_result, (*_COMBAT_COPIED_FIELDS, *_COMBAT_TURN_EXTRA_FIELDS)), world_state
    )
    projected.update(_roll_fields(action_result))
    projected.update(_spell_save_total(action_result))
    _overlay_step_rolls(projected.get("economy_steps"), action_result.get("economy_steps"))
    enemy_action = action_result.get("enemy_action")
    if isinstance(enemy_action, Mapping):
        projected["enemy_action"] = _sanitize_combat_names(
            {**_project_fields(enemy_action, _COMBAT_COPIED_FIELDS), **_roll_fields(enemy_action)}, world_state
        )
    enemy_actions = action_result.get("enemy_actions")
    if isinstance(enemy_actions, list):
        projected["enemy_actions"] = [
            _sanitize_combat_names(
                {**_project_fields(item, _COMBAT_COPIED_FIELDS), **_roll_fields(item)}, world_state
            )
            for item in enemy_actions
            if isinstance(item, Mapping)
        ]
    death_save = projected.get("death_save")
    if isinstance(death_save, dict) and death_save.get("outcome") == "revived":
        projected.setdefault("healing", 1)  # a natural 20 on a death save: one Hit Point, read from the outcome, never saved
        projected.setdefault("heal_source", "death_save")
    try:
        validated = CombatTurnResult.model_validate(projected, strict=True)
    except ValidationError:
        raise CombatResultSerializationError(
            "Invalid combat result."
        ) from None
    return validated.model_dump(exclude_unset=True)


def serialize_combat_state(value: Any, world_state: Any = None) -> dict[str, Any]:
    """Expose only the public scheduler fields and canonical combatant status."""
    combat = value if isinstance(value, Mapping) else {}
    current_actor_id = combat.get("current_actor_id")
    participants = combat.get("participants")
    records = combat.get("participant_records")
    projected = {
        "active": combat.get("active", False),
        "combat_id": combat.get("combat_id"),
        "status": combat.get(
            "status",
            "active" if combat.get("active") is True else "ended",
        ),
        "round": combat.get("round", 0),
        "initiative_order": copy.deepcopy(combat.get("initiative_order", [])),
        "current_turn_index": combat.get("current_turn_index", 0),
        "current_actor_id": current_actor_id,
        "turn_owner": current_actor_id,
        "participants": copy.deepcopy(
            participants if isinstance(participants, list) else []
        ),
        "participant_records": [
            {
                **(lambda item: {
                    **item,
                    "name": _public_combat_name(
                        record.get("id"), item.get("name"), world_state
                    ),
                })(_project_fields(
                    record,
                    (
                        "id",
                        "kind",
                        "name",
                        "current_hp",
                        "max_hp",
                        "armor_class",
                        "status",
                        "primary_action_available",
                        "initiative",
                    ),
                )),
                "is_current_actor": record.get("id") == current_actor_id,
            }
            for record in (records if isinstance(records, list) else [])
            if isinstance(record, Mapping)
        ],
        "target_id": combat.get("target_id"),
        "end_reason": combat.get("end_reason"),
    }
    try:
        validated = CombatStateProjection.model_validate(projected, strict=True)
    except ValidationError:
        raise ValueError("Invalid combat state projection.") from None
    return validated.model_dump()


def serialize_combat_history_entry(
    combat_result: dict[str, Any] | None,
    session: Any,
) -> dict[str, Any] | None:
    """Wrap a validated engine result in a stable server-generated event ID."""
    if combat_result is None:
        return None
    try:
        snapshot = session.serialize_game_state()
        flags = snapshot.get("world_state", {}).get("flags", {})
        turn_index = flags.get("turn_index")
        if type(turn_index) is not int or turn_index < 0:
            raise ValueError("Invalid canonical turn index.")
        entry = CombatHistoryEntry(
            event_id=str(uuid.uuid4()),
            turn_index=turn_index,
            result=combat_result,
        )
    except (AttributeError, TypeError, ValueError, ValidationError):
        raise CombatResultSerializationError(
            "Invalid combat history entry."
        ) from None
    return entry.model_dump(exclude_unset=True)


def _rolled_view(action_result: Any) -> Any:
    """A turn that made a d20 check without being a plain skill check shows the roll the engine made, as one.

    A flight, a stand-down, a hideout or adventure check carries the whole check under `check_roll`; a forage carries
    it flat. The values are copied from that one roll; the outcome is the resolution's own.
    """
    if not isinstance(action_result, Mapping) or action_result.get("action") == "skill_check":
        return action_result
    nested = action_result.get("check_roll")
    if isinstance(nested, Mapping) and "dice" in nested:
        source = nested
    elif action_result.get("action") == "foraging" and "dice" in action_result:
        source = action_result
    else:
        return action_result
    resolution = source.get("resolution")
    outcome = resolution.get("outcome") if isinstance(resolution, Mapping) else None
    if not isinstance(outcome, str):
        return action_result
    view = {**source, "action": "skill_check", "outcome": outcome.lower()}
    if type(source.get("total_bonus")) is int:
        # The turn may have moved on since the roll (a road walked past midnight can add exhaustion), so this roll is
        # judged by the modifiers it recorded, not by the character as it stands afterwards.
        view["recorded_total_modifier"] = source["total_bonus"]
    return view


def _recorded_modifier(action_result: Mapping[str, Any], annotated: bool) -> Any:
    """The whole modifier the roll itself recorded, or None when the roll is judged against the character.

    The turn may have moved on since the roll: an experience award in the same turn can raise the proficiency bonus
    (level 5), so the character as it stands afterwards is not the witness of a roll that wrote its own parts down.
    """
    if "recorded_total_modifier" in action_result:
        return action_result["recorded_total_modifier"]
    resolution = action_result.get("resolution")
    if annotated or not isinstance(resolution, Mapping) or "modifier_breakdown" not in resolution:
        return None  # a feature's evidence is its own witness; a roll without its parts has none but the character
    return action_result.get("total_bonus", resolution.get("total_modifier"))


def _require_recorded_parts(
    recorded: Any, resolution: Any, ability_modifier: Any, proficiency_modifier: Any, proficiency_now: int,
) -> None:
    """Refuse recorded parts that do not add up, or that the engine could not have rolled for this character.

    The proficiency bonus only rises, and exhaustion is the only circumstance: it lowers the roll.
    """
    parts = resolution.get("modifier_breakdown") if isinstance(resolution, Mapping) else None
    values: list[Any] = []
    if isinstance(parts, Mapping):
        values = [parts.get(name) for name in ("ability_modifier", "proficiency_modifier", "circumstantial_modifier")]
    if (not values or any(type(value) is not int for value in (recorded, *values))
            or values[:2] != [ability_modifier, proficiency_modifier] or values[2] > 0
            or sum(values) != recorded or resolution.get("total_modifier") != recorded
            or proficiency_modifier > proficiency_now or (proficiency_now > 0 and proficiency_modifier == 0)):
        raise SkillCheckResultSerializationError("Invalid skill-check result.")


def _difficulty_name(dc: Any, nested: bool) -> str:
    """The named step of a DC; one between two steps takes the first step at or above it.

    D-269: max(15, Intelligence score) falls between two steps. Below 15 only a nested roll (`_rolled_view`) does: the
    flight and stand-down checks (DC 12).
    """
    steps = game.DIFFICULTY_DC
    if dc in steps.values() or steps["easy" if nested else "medium"] <= dc <= max(steps.values()):
        return next(label for label, configured_dc in steps.items() if configured_dc >= dc)
    raise SkillCheckResultSerializationError("Invalid skill-check result.")


def serialize_skill_check_result(
    action_result: Any,
    session: Any,
    *,
    check_evidence: list[Any] | None = None,
) -> dict[str, Any] | None:
    """Expose only a validated projection of a Python-owned skill check."""
    action_result = _rolled_view(action_result)
    # A deed that rolled carries the same dice as a plain check, so the player sees it the same way; so does a talk
    # whose coin ask rolled (D-166, `game._show_coin_roll`).
    rolled = isinstance(action_result, Mapping) and (
        action_result.get("action") == "skill_check"
        or (action_result.get("action") in {"theft", "arson"} and "dice" in action_result)
        or (action_result.get("action") == "dialogue" and action_result.get("coin_ask_roll") is True))
    if not rolled:
        if check_evidence is not None:
            raise SkillCheckResultSerializationError("Feature evidence requires a completed check.")
        return None

    skill = action_result.get("skill")
    ability = action_result.get("ability")
    d20 = action_result.get("dice")
    ability_modifier = action_result.get("modifier")
    proficiency_modifier = action_result.get("proficiency_bonus")
    total = action_result.get("total")
    dc = action_result.get("dc")
    outcome = action_result.get("outcome")
    advantage = action_result.get("advantage", False)
    disadvantage = action_result.get("disadvantage", False)
    expertise = action_result.get("expertise", False)
    dice_rolls = action_result.get("dice_rolls", [d20])
    resolution = action_result.get("resolution")

    if not isinstance(skill, str) or skill not in game.SKILLS:
        raise SkillCheckResultSerializationError("Invalid skill-check result.")
    annotation = {}
    if check_evidence is not None:
        if type(check_evidence) is not list or len(check_evidence) != 1:
            raise SkillCheckResultSerializationError("Invalid skill-check evidence.")
        try:
            annotation = (fighter_features.tactical_mind_annotation(check_evidence[0], action_result)
                          if type(check_evidence[0]) is fighter_features.TacticalMindEvidence
                          else barbarian_rage.primal_knowledge_annotation(check_evidence[0], action_result))
            if outcome != str(resolution.get("outcome", "")).lower():
                raise ValueError("Feature outcome does not match the completed resolution.")
        except ValueError:
            raise SkillCheckResultSerializationError("Invalid skill-check evidence.") from None
    if ability != game.SKILLS[skill] and not annotation:
        raise SkillCheckResultSerializationError("Invalid skill-check result.")
    if any(
        type(value) is not int
        for value in (d20, ability_modifier, proficiency_modifier, total, dc)
    ):
        raise SkillCheckResultSerializationError("Invalid skill-check result.")

    difficulty = _difficulty_name(dc, "recorded_total_modifier" in action_result)
    character = getattr(session, "character", None)
    if not isinstance(character, Mapping):
        raise SkillCheckResultSerializationError("Invalid skill-check result.")
    proficient_skills = character.get("proficient_skills")
    if not isinstance(proficient_skills, (list, tuple)):
        raise SkillCheckResultSerializationError("Invalid skill-check result.")
    proficient = skill in proficient_skills
    expertise_skills = character.get("expertise_skills", ())
    if not isinstance(expertise_skills, (list, tuple, set)):
        raise SkillCheckResultSerializationError("Invalid skill-check result.")
    expected_expertise = proficient and skill in expertise_skills
    character_proficiency_bonus = character.get("proficiency_bonus")
    modifiers = character.get("modifiers")
    recorded_modifier = _recorded_modifier(action_result, check_evidence is not None)
    if (
        type(character_proficiency_bonus) is not int
        or character_proficiency_bonus < 0
        or not isinstance(modifiers, Mapping)
        # A nested roll (`_rolled_view`) is judged by its recorded parts alone.
        or ("recorded_total_modifier" not in action_result and modifiers.get(ability) != ability_modifier)
    ):
        raise SkillCheckResultSerializationError("Invalid skill-check result.")

    expected_proficiency_modifier = (
        character_proficiency_bonus * (2 if expected_expertise else 1)
        if proficient
        else 0
    )
    tool = action_result.get("tool")
    if tool is not None:
        import equipment_economy
        if (tool != "Thieves' Tools" or skill != "Sleight of Hand"
                or not any(equipment_economy.label(i) == tool for i in session.world_state["inventory"])):
            raise SkillCheckResultSerializationError("Invalid tool check.")
        if tool in character.get("proficient_tools", []) and not proficient:
            expected_proficiency_modifier = character_proficiency_bonus
    import weapon_attack
    if recorded_modifier is not None:
        _require_recorded_parts(recorded_modifier, resolution, ability_modifier, proficiency_modifier,
                                expected_proficiency_modifier)
        total_modifier = recorded_modifier
        expected_proficiency_modifier = proficiency_modifier
    else:
        total_modifier = (ability_modifier + proficiency_modifier - 2 * weapon_attack.exhaustion(character)
                          + annotation.get("tactical_mind_roll", 0))
    if (
        d20 < 1
        or d20 > 20
        or proficiency_modifier < 0
        or proficiency_modifier != expected_proficiency_modifier
        or total != d20 + total_modifier
        or expertise is not expected_expertise
        or type(advantage) is not bool
        or type(disadvantage) is not bool
        or not isinstance(dice_rolls, list)
        or any(type(roll) is not int or not 1 <= roll <= 20 for roll in dice_rolls)
        or (
            (advantage != disadvantage)
            and (
                len(dice_rolls) != 2
                or (max(dice_rolls) if advantage else min(dice_rolls)) != d20
            )
        )
        or (
            (advantage == disadvantage)
            and (len(dice_rolls) != 1 or dice_rolls[0] != d20)
        )
        or (
            resolution is not None
            and (
                not isinstance(resolution, Mapping)
                or resolution.get("resolution_type") != "skill_check"
                or resolution.get("selected_roll") != d20
                or resolution.get("total") != total
            )
        )
    ):
        raise SkillCheckResultSerializationError("Invalid skill-check result.")

    try:
        projected_values = dict(
            skill=skill,
            ability=ability,
            d20=d20,
            proficient=proficient,
            ability_modifier=ability_modifier,
            proficiency_modifier=proficiency_modifier,
            total_modifier=total_modifier,
            total=total,
            difficulty=difficulty,
            dc=dc,
            outcome=outcome,
        )
        if advantage != disadvantage:
            projected_values["d20_rolls"] = dice_rolls
        if "advantage" in action_result:
            projected_values["advantage"] = advantage
        if "disadvantage" in action_result:
            projected_values["disadvantage"] = disadvantage
        if "expertise" in action_result:
            projected_values["expertise"] = expertise
        if isinstance(resolution, Mapping):
            for field in ("action_id", "resolution_id"):
                if resolution.get(field) is not None:
                    projected_values[field] = resolution[field]
        projected_values.update(annotation)
        projected = SkillCheckResult(**projected_values)
    except ValidationError:
        raise SkillCheckResultSerializationError(
            "Invalid skill-check result."
        ) from None
    return projected.model_dump(exclude_none=True)


def _way_out_projection(world: dict[str, Any]) -> dict[str, str] | None:
    """The way out a flight would take from here, named for the panel; reading writes nothing."""
    location = world.get("location")
    name = exits.way_out_name(world, location)
    if name is None:
        return None
    out = exits.way_out(world, location)
    return {"id": out if out is not None else f"{location}:side_street", "name": name}


def _visited_counters(world: dict[str, Any]) -> list[dict[str, Any]]:
    """A visited place where someone serves has a counter even with no shop record; the journal lists it."""
    import shop_trade
    scenes = (world.get("scene_state") or {}).get("scenes") or {}
    listed = {shop.get("location") for shop in world.get("shops", []) if isinstance(shop, dict)}
    rows = []
    for place_id, scene in scenes.items():
        record = world.get("locations", {}).get(place_id)
        if not isinstance(scene, dict) or scene.get("last_visit_turn") is None or place_id in listed:
            continue
        if not isinstance(record, dict) or not isinstance(record.get("name"), str):
            continue
        vendor = next((npc for npc in scheduled_events.visible_npcs(world)
                       if npc.get("location") == place_id and shop_trade.is_vendor(world, npc)), None)
        if vendor is not None:
            rows.append({"id": f"counter:{place_id}", "name": record["name"],
                         "description": record.get("description", ""), "location": place_id,
                         "tags": ["counter"], "shopkeeper_id": vendor.get("id")})
    return rows


def _spellcasting_projection(session: Any, casting: Any, points: Any) -> dict[str, Any] | None:
    """The caster's spells and slots; the sorcery points ride along when the character has them."""
    if casting is None:
        return None
    return {
        **{key: copy.deepcopy(casting[key]) for key in ("cantrips", "prepared", "slots", "slot_turn")},
        "slot_maximums": spell_scope.slot_maximums(getattr(session, "character", None), casting),
        **({"sorcery_points": points, "convert_spell_slot": {"options": sorcery_points.conversion_options(session)}}
           if points is not None else {}),
    }


def serialize_session_state(
    session: Any,
    journal: dict[str, Any] | None = None,
    lore_state: Any = None,
) -> dict[str, Any]:
    """Project the engine snapshot without exposing prompts or private internals."""
    import bounded_encounter
    bounded_state = bounded_encounter.public_projection(session) if isinstance(session, game.GameSession) else None
    snapshot = session.serialize_game_state()
    player = snapshot.get("player", {})
    world = snapshot.get("world_state", {})
    flags = world.get("flags", {})

    raw_locations = world.get("locations", {})
    known_location_ids = exploration.known_locations(world)
    visible_npcs = [
        projected
        for npc in exploration.player_entities(world, scheduled_events.visible_npcs(world))
        if (projected := living_world.public_npc_projection(npc)) is not None
    ]
    visible_world = {
        **world,
        "features": exploration.player_entities(world, world.get("features", [])),
        "shops": exploration.player_entities(world, world.get("shops", [])),
        "doors": exploration.visible_doors(world),
        "npcs": visible_npcs,
    }
    locations = {
        str(location_id): _project_fields(record, _LOCATION_FIELDS)
        for location_id, record in raw_locations.items()
        if isinstance(raw_locations, Mapping)
        and isinstance(record, Mapping)
        and location_id in known_location_ids
    } if isinstance(raw_locations, Mapping) else {}
    world_metadata = world_metadata_for_state(
        world,
        getattr(session, "world_metadata", None),
    )
    points = sorcery_points.projection(session) if isinstance(session, game.GameSession) else None
    character = _project_fields(player, _PLAYER_FIELDS)
    rage = barbarian_rage.projection(session) if isinstance(session, game.GameSession) else None
    if rage is not None:
        character["rage"] = rage
    primal_check = barbarian_rage.primal_knowledge_projection(session) if isinstance(session, game.GameSession) else None
    if primal_check is not None:
        character["primal_knowledge_check"] = primal_check
    fighter = fighter_features.projection(session) if isinstance(session, game.GameSession) else None
    if fighter is not None:
        character["fighter"] = fighter
    paladin = paladin_features.projection(session) if isinstance(session, game.GameSession) else None
    if paladin is not None:
        character["paladin"] = paladin
    rogue = rogue_features.projection(session) if isinstance(session, game.GameSession) else None
    if rogue is not None:
        character["rogue"] = rogue
    monk = monk_features.projection(session) if isinstance(session, game.GameSession) else None
    if monk is not None:
        character["monk"] = monk
    dice = hit_dice.projection(session) if isinstance(session, game.GameSession) else None
    if dice is not None:
        character["hit_dice"] = dice
    if player.get("class") in ("Barbarian", "Fighter", "Monk", "Paladin", "Rogue") or (
            player.get("class") in ("Sorcerer", "Wizard", "Cleric") and "progression_level" in player):
        disclosure = character_progression.progression_disclosure(
            player["class"], character_progression.applied_level(player),
            rage_adopted=rage is not None, points_adopted=points is not None,
        )
        character["progression_effects_pending"] = disclosure["supported"] + disclosure["pending"]
    if isinstance(player, Mapping):
        _overlay_live_spell_fields(character, session, player)
    # Native casting owns remaining slots. The legacy character field remains
    # a compatibility projection, not a second pool or a save migration.
    if world.get("spellcasting_v1") is not None:
        character["spell_slots_remaining"] = copy.deepcopy(world["spellcasting_v1"]["slots"])
    expertise_skills = player.get("expertise_skills")
    character["expertise_skills"] = (
        list(expertise_skills)
        if isinstance(expertise_skills, (list, tuple))
        else []
    )
    character["species"] = player.get("species", player.get("race"))
    character["giant_ancestry"] = player.get("giant_ancestry")
    import dragonborn_breath  # D-233: the chosen dragon and the Breath Weapon uses left (Dragonborn only)
    character["draconic_ancestry"] = player.get("draconic_ancestry")
    character["breath_weapon_uses_remaining"] = (
        dragonborn_breath.uses_left(player) if dragonborn_breath.is_dragonborn(player) else None)
    trait_state = player.get("species_trait_state")
    character["species_trait_state"] = copy.deepcopy(
        trait_state
        if isinstance(trait_state, Mapping)
        else (
            game._new_species_trait_state(
                character["species"], player.get("proficiency_bonus", 2)
            )
            if character["species"] in game.SPECIES_WITH_TRAIT_STATE
            else None
        )
    )
    character["speed_ft"] = player.get(
        "speed_ft", 35 if character["species"] == "Goliath" else 30
    )
    character["origin_feat"] = player.get("origin_feat")
    character["species_bonus_feat"] = player.get("species_bonus_feat")
    species_bonus_skills = player.get("species_bonus_skills")
    character["species_bonus_skills"] = (
        list(species_bonus_skills)
        if isinstance(species_bonus_skills, (list, tuple))
        else []
    )
    origin_feats = player.get("origin_feats")
    character["origin_feats"] = (
        list(origin_feats)
        if isinstance(origin_feats, (list, tuple))
        else ([character["origin_feat"]] if character["origin_feat"] else [])
    )
    raw_death_state = world.get("death_state", {})
    raw_death_state = (
        raw_death_state if isinstance(raw_death_state, Mapping) else {}
    )
    player_status = world.get("player_combat_status", "active")
    death_status = (
        "dead"
        if raw_death_state.get("dead") is True or player_status == "dead"
        else "stable"
        if raw_death_state.get("stable") is True
        else "unconscious"
        if player_status == "unconscious"
        else "active"
    )
    projected_death_state = {
        "mode": raw_death_state.get("mode", "NORMAL"),
        "status": death_status,
        "successes": raw_death_state.get("successes", 0),
        "failures": raw_death_state.get("failures", 0),
        "stable": raw_death_state.get("stable", False),
        "dead": raw_death_state.get("dead", False),
        "terminal": raw_death_state.get("terminal", False),
        "prone": raw_death_state.get("prone", False),
        "last_call_open": (
            death_status == "dead"
            and raw_death_state.get("terminal") is not True
            and raw_death_state.get("last_call") is None
        ),
        "last_death_save": copy.deepcopy(
            raw_death_state.get("last_death_save_result")
        ),
        "last_resolution": copy.deepcopy(
            raw_death_state.get("last_resolution")
        ),
    }
    try:
        death_state = DeathStateProjection.model_validate(
            projected_death_state, strict=True
        ).model_dump(exclude_none=True)
    except ValidationError:
        raise ValueError("Invalid death state projection.") from None
    quest_view = quest_log.view(
        world, lore_state if lore_state is not None else getattr(session, "campaign_lore_state", None)
    )
    quest_state = quest_log.api_quest_records(world)
    offers = [
        {
            "quest_id": item["quest_id"],
            "title": item["title"],
            "description": item["description"],
            "giver_npc_id": item.get("giver_npc_id"),
            "objectives": [
                {
                    "objective_id": objective["objective_id"],
                    "description": objective["description"],
                    "kind": objective["type"],
                    "target": objective["target"],
                    "required_count": objective.get("required_count", 1),
                }
                for objective in item["objectives"]
            ],
        }
        for item in session.quest_offers()
    ]
    return {
        "location": copy.deepcopy(world.get("location")),
        "campaign_time": campaign_time.public_time(world),
        "known_scheduled_events": scheduled_events.public_events(world),
        "pending_event_decisions": scheduled_events.public_pending(world),
        "journey": timed_gameplay.public_journey(world),
        "expedition": timed_gameplay.public_expedition(session, snapshot=snapshot),
        "scene": living_world.public_scene_projection(
            visible_world, flags.get("turn_index", 0),
            (getattr(session, "character", None) or {}).get("current_hp"),
        ),
        "conversation": _conversation_projection(visible_world),
        "world": world_metadata,
        "journal": copy.deepcopy(
            journal if journal is not None else empty_campaign_journal()
        ),
        "locations": locations,
        "character": character,
        "inventory": equipment_economy.public_inventory(world),
        "spellcasting": _spellcasting_projection(session, world.get("spellcasting_v1"), points),
        "concentration": spell_concentration.projection(session) if isinstance(session, game.GameSession) else None,
        "npcs": [
            {**dict.fromkeys(_NPC_NULLABLE_REQUIRED_FIELDS), **npc}
            for npc in _project_list(visible_world["npcs"], _NPC_FIELDS)
        ],
        "shops": _project_list([living_world.public_shop_projection(world, shop) for shop in exploration.player_entities(world, world.get("shops", []))] + _visited_counters(world), _SHOP_FIELDS),
        "features": _project_list(exploration.player_entities(world, world.get("features", [])), _FEATURE_FIELDS),
        "doors": _project_list(exploration.visible_doors(world), _DOOR_FIELDS),
        "way_out": _way_out_projection(world),
        "combat": {
            **serialize_combat_state(world.get("combat", {}), world),
            "action_economy": game.action_economy.projection(session)
            if isinstance(session, game.GameSession) and world.get("combat", {}).get("active") else None,
        },
        "player_combat_status": copy.deepcopy(
            world.get("player_combat_status", "active")
        ),
        "death_state": death_state,
        "turn_index": copy.deepcopy(flags.get("turn_index", 0)),
        "quest_log": quest_view,
        "quests": quest_state,
        "quest_offers": offers,
        "adventure": interaction_adventure.public(world),
        "campaign_adventures": adventure_projection.journal(
            world,
            lore_state if lore_state is not None else getattr(session, "campaign_lore_state", None),
        ),
        **_known_projection(session, world, lore_state),
        "exploration": exploration.public_projection(world),
        **({"bounded_encounter": bounded_state} if bounded_state is not None else {}),
        "scene_incidents": incident_projection.scene_annotation(world),
        **_economic_projection(world),
    }


def _economic_projection(world: Any) -> dict[str, Any]:
    """The one open card (C12) and the player's own purse; NPC balances and the inner acceptance stay private.

    Read from the save copy, so the live world is never normalised; neither field is part of the save itself.
    """
    import dataclasses
    import economic_actions
    world = world if isinstance(world, dict) else {}
    offer = economic_actions.prepared_offer(world)
    if offer is not None and offer.counter_binding is not None:
        import shop_trade
        if not shop_trade.binding_matches(world, offer):
            offer = None  # the counter moved on (a sale, a new quote): hidden, not changed, so Undo can reopen it
    card = None
    if offer is not None:
        state = economic_actions.EconomicState(world=world, character=None)
        card = dataclasses.asdict(economic_actions.public_offer(state, offer))
    return {"economic_offer": card, "wallet": {"total_cp": economic_actions.wallet_total_cp(world)}}


def _known_projection(session: Any, world: Any, lore_state: Any = None) -> dict[str, Any]:
    projection = read_player_knowledge(
        lore_state if lore_state is not None else getattr(session, "lore_authority", None),
        world,
        PRODUCTION_REGISTRY,
    )
    return {
        "known_lore": projection["known_facts"],
        "known_factions": projection["known_factions"],
    }


def redact_sensitive_values(value: Any) -> Any:
    """Remove exact configured secret values from all API response strings."""
    secrets = [
        secret
        for secret in (
            os.environ.get("OLLAMA_HOST"),
            os.environ.get("OLLAMA_PROXY_TOKEN"),
        )
        if secret
    ]

    def redact(item: Any) -> Any:
        if isinstance(item, str):
            result = item
            for secret in secrets:
                result = result.replace(secret, "[redacted]")
            return result
        if isinstance(item, Mapping):
            return {
                redact(str(key)): redact(child)
                for key, child in item.items()
            }
        if isinstance(item, (list, tuple)):
            return [redact(child) for child in item]
        return item

    return redact(value)
