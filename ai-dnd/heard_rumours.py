"""Places and trails an NPC names in speech: recorded as heard rumours, never as quests, rewards or money."""
from __future__ import annotations

import os
import re
from typing import Any

import local_places
import npc_statements
import town_knowledge
import world_threads

MAX_RUMOURED_PER_SETTLEMENT = 24
MAX_HEARD = 64
MAX_NAME = 60
MAX_ABOUT = 120
_NAME_SHAPE = re.compile(r"[\w .’'-]+", flags=re.UNICODE)


def lane_enabled() -> bool:
    return os.environ.get("AI_DND_RUMOUR_LANE", "1").strip().casefold() not in {"0", "off"}


def base_name(text: str) -> str:
    """'Eski Mahzen'de' -> 'Eski Mahzen': a lowercase Turkish suffix ending a word after an apostrophe goes (not off a name part under 3 letters); D'Arcy, Ba'al stay."""
    cleaned = re.sub(r"(?<=\w{3})['’][a-zçğıöşü]{1,9}(?=[\s.,!?;:]|$)", "", str(text))
    return " ".join(cleaned.split())


def _rumoured_places(world: dict[str, Any], settlement_id: str) -> list[dict[str, Any]]:
    return [
        record for record in world.get("locations", {}).values()
        if isinstance(record, dict) and record.get("rumoured") and record.get("parent_location_id") == settlement_id
    ]


def _evict_oldest_unvisited(world: dict[str, Any], rumours: list[dict[str, Any]], settlement_id: str) -> bool:
    """Never a place something still points at: a thread's place, a resident's home, the pending destination, a place an NPC statement refers to."""
    state = world_threads.view(world)
    in_use = set(world_threads._used_places(state, settlement_id)) if state else set()
    pending = (world.get("flags") or {}).get("pending_destination")
    said = {ref.get("location_id") for ref in npc_statements.view(world).get("references", []) if isinstance(ref, dict)}
    unvisited = [record for record in _rumoured_places(world, settlement_id)
                 if not record.get("visited") and not record.get("resident_name")
                 and record["id"] not in in_use and record["id"] != pending and record["id"] not in said]
    if not unvisited:
        return False
    oldest = min(unvisited, key=lambda record: int((record.get("provenance") or {}).get("turn", 0) or 0))
    del world["locations"][oldest["id"]]
    for entry in rumours:
        if entry.get("place_id") == oldest["id"]:
            entry["place_id"] = None
    return True


def _next_id(rumours: list[dict[str, Any]]) -> str:
    numbers = [int(entry["id"][7:]) for entry in rumours
               if isinstance(entry.get("id"), str) and entry["id"][7:].isdigit()]
    return f"rumour_{max(numbers, default=0) + 1:03d}"


def said_in(text: Any, name: Any) -> bool:
    """True when the folded base name occurs in the folded spoken text: a person names only what they said aloud."""
    if not isinstance(text, str) or not isinstance(name, str):
        return False
    folded = npc_statements.fold(base_name(name))
    if not folded:
        return False
    # "birebir": the name starts a word and ends at a word edge or an apostrophe suffix ("Eski Mahzen'e"), never inside one.
    return re.search(rf"(?<!\w){re.escape(folded)}(?!\w)", npc_statements.fold(text)) is not None


def own_line(world: dict[str, Any], npc: Any, player_input: Any) -> str | None:
    """D-249 F2: asked about a place or trail she herself named, a person says what she said, never "I heard nothing"."""
    import town_rumours
    if not isinstance(npc, dict):
        return None
    for entry in reversed(world.get("heard_rumours") or []):
        if not isinstance(entry, dict) or not isinstance(entry.get("text"), str) or not town_rumours._spoke(entry, npc):
            continue
        name, _, about = entry["text"].partition(": ")
        if said_in(player_input, name):
            about = about.strip().rstrip(".")
            return f"{name} mi? Duyduğum şu: {about}." if about else f"{name} adını duydum; fazlasını bilmem."
    return None


def _exact_place(world: dict[str, Any], settlement_id: str, folded: str) -> str | None:
    """A place of this settlement (or the settlement itself) whose name or alias equals the name exactly."""
    for place_id, record in world.get("locations", {}).items():
        if not isinstance(record, dict) or (place_id != settlement_id and record.get("parent_location_id") != settlement_id):
            continue
        aliases = record.get("aliases")
        names = [record.get("name"), *(aliases if isinstance(aliases, list) else [])]
        if folded in {npc_statements.fold(item) for item in names if isinstance(item, str)}:
            return place_id
    return None


def _rumour_place(locations: dict[str, Any], entry: dict[str, Any]) -> dict[str, Any] | None:
    held = locations.get(str(entry.get("place_id")))
    if isinstance(held, dict) and (held.get("provenance") or {}).get("source") == "npc_rumour":
        return held
    return None


def _repeat(locations: dict[str, Any], entry: dict[str, Any], npc: dict[str, Any], about: str, turn: int) -> dict[str, Any]:
    """Said again: every speaker is kept (first first), the first claim wins (a bare entry and its place take one), the turn is renewed."""
    speakers = entry.get("speakers")
    if not isinstance(speakers, list):
        speakers = [entry["said_by"]] if entry.get("said_by") else []
    entry["speakers"] = speakers if npc.get("id") in speakers else [*speakers, npc.get("id")]
    held = _rumour_place(locations, entry)
    if about and ": " not in str(entry.get("text", "")):
        entry["text"] = f"{entry['text']}: {about}"
        if held is not None:
            held["description"] = about
    entry["turn"] = turn
    if held is not None:
        held["provenance"]["turn"] = turn
    return entry


def record_mention(game: Any, world: dict[str, Any], npc: dict[str, Any], mention: Any, turn: int) -> dict[str, Any] | None:
    """Store what an NPC said about a place or trail; None when rejected or the lane is off. Never raises on bad input."""
    if not lane_enabled() or not isinstance(mention, dict) or not isinstance(npc, dict):
        return None
    kind = mention.get("kind")
    if kind not in ("place", "trail"):
        return None
    raw_name = mention.get("name")
    if not isinstance(raw_name, str):
        return None
    name = base_name(raw_name)
    if not name or len(name) > MAX_NAME or not _NAME_SHAPE.fullmatch(name) or "_" in name:
        return None
    folded = npc_statements.fold(name)
    for other in world.get("npcs", []):
        if isinstance(other, dict) and folded in {npc_statements.fold(other.get("name")),
                                                    npc_statements.fold(other.get("public_name"))}:
            return None
    about = mention.get("about")
    about = " ".join(about.split())[:MAX_ABOUT] if isinstance(about, str) else ""
    if town_knowledge.names_coin(about):
        about = ""  # a price, sum or item value is no place description: the place is kept, the claim is not
    # D-249 X1: the claim is cleaned on its own, so a place that already exists keeps what was said about it.
    about = town_knowledge.without_unbacked_money(game.clean_location_description(about, whole_words=True))
    settlement_id = local_places.settlement_of(world, npc.get("location"))
    if not settlement_id:
        return None
    place_kind = mention.get("place_kind")
    locations = world.get("locations")
    if not isinstance(locations, dict):
        return None
    rumours = world.get("heard_rumours")
    if not isinstance(rumours, list):
        rumours = []
    place_id = None
    if kind == "place":
        linked = _exact_place(world, settlement_id, folded)
        if linked:
            place_id = linked
        elif place_kind not in local_places.PLACE_KINDS:
            return None
    for entry in rumours:
        if entry.get("settlement_id") == settlement_id and entry.get("kind") == kind and npc_statements.fold(str(entry.get("text", "")).partition(": ")[0]) == folded:
            return _repeat(locations, entry, npc, about, turn)
    if kind == "place" and place_id is None:
        if len(_rumoured_places(world, settlement_id)) >= MAX_RUMOURED_PER_SETTLEMENT:
            _evict_oldest_unvisited(world, rumours, settlement_id)
        known = set(locations)
        record = local_places.create_local_place(world, settlement_id, place_kind, name=name, rumoured=True)
        if record is not None:
            if record["id"] not in known:
                record["rumoured"] = True
                record["provenance"] = {"source": "npc_rumour", "said_by": npc.get("id"), "turn": turn}
                if about:
                    record["description"] = about
            place_id = record["id"]
    entry = {
        "id": _next_id(rumours),
        "text": f"{name}: {about}" if about else name,
        "said_by": npc.get("id"),
        "speakers": [npc.get("id")],
        "kind": kind,
        "place_id": place_id,
        "settlement_id": settlement_id,
        "turn": turn,
    }
    rumours.append(entry)
    world["heard_rumours"] = rumours
    del rumours[:-MAX_HEARD]
    return entry


def heard_in_speech(world: dict[str, Any], settlement_id: str, reference: str) -> str | None:
    """The NPC of this settlement who said the name aloud (recent speech log), else None. Off when the lane is off."""
    if not lane_enabled() or not isinstance(world, dict) or not isinstance(settlement_id, str) or not settlement_id:
        return None
    log = world.get("npc_speech_log")
    if not isinstance(log, dict) or not isinstance(reference, str):
        return None
    for npc in world.get("npcs", []):
        if not isinstance(npc, dict) or local_places.settlement_of(world, npc.get("location")) != settlement_id:
            continue
        entries = log.get(npc.get("id"))
        if isinstance(entries, list) and any(isinstance(entry, dict) and said_in(entry.get("npc"), reference)
                                             for entry in entries):
            return npc["id"]
    return None
