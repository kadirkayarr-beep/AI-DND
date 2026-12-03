"""What one person of a town knows and will say about it.

Read-only over saved campaign data: places, the public face of world threads, and
for a thread's owner its terms. Everything is decided by Python and is the same
every time for the same person: who knows what comes from a hash of the campaign
seed, the person and the item, so people differ and nobody changes their story.
Some people know little, some will not talk to a stranger at all.

The result goes into the speech prompt as plain lines the model voices; it decides
nothing. A truth label or another person's terms never enter it, and a future outcome
enters only as this owner's own plan, never as something that has happened.
What the model then named is matched back to these listed items by id, so "oraya"
reaches a real place without any new phrase pattern.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
from functools import lru_cache
from typing import TYPE_CHECKING, Any

import living_world
import local_places
import name_catalog
import npc_statements
import relationships
import town_rumours
import turn_close
import vouching
import world_happenings
import world_threads

if TYPE_CHECKING:
    from collections.abc import Mapping

    from world_record_types import Thread

MAX_ITEMS = 10
MAX_BYTES = 1500
PLACE_TEXT = 120  # characters of a place's description in its knowledge line
ISSUE_TEXT = 80
TOWN_TEXT = 160
_NUMBERS = {1: "bir", 2: "iki", 3: "üç", 4: "dört", 5: "beş"}
_SENTENCE_END = re.compile(r"(?<=[.!?…])\s")
GONE_WINDOW = 86400
CLOSED_PERCENT = 15  # people who will not discuss the town with a stranger
BOARD_LINES = 3
_LOG = logging.getLogger(__name__)


def log_failure() -> None:
    _LOG.exception("Town knowledge could not be read.")


def log_thread_failure(session: Any) -> None:
    """A thread writer of a model-read line broke: log it and let the turn go on without one."""
    log_failure()
    session._thread_turn = None


def _percent(world: dict[str, Any], *parts: Any) -> int:
    seed = living_world._campaign_seed(world)
    digest = hashlib.sha256("\x00".join((seed, *map(str, parts))).encode("utf-8")).digest()
    return digest[0] * 100 // 256


def _settlement(world: dict[str, Any]) -> str | None:
    return local_places.settlement_of(world, world.get("location"))


def _coverage(npc: dict[str, Any]) -> int:
    coverage = world_threads.catalog().get("coverage") or {}
    role = npc_statements.fold(npc.get("role") or "")
    for word, percent in (coverage.get("roles") or {}).items():
        if word in role:
            return percent
    return coverage.get("default", 35)


def owned_threads(world: dict[str, Any], npc: dict[str, Any]) -> list[Thread]:
    place_id = npc.get("place_role_of")
    return [t for t in world_threads.owned(world) if place_id and t.get("place_id") == place_id]


def is_closed_mouthed(world: dict[str, Any], npc: dict[str, Any]) -> bool:
    """The same person always answers the same way; someone with work to give does talk."""
    place = world.get("locations", {}).get(npc.get("place_role_of")) or {}
    return (not owned_threads(world, npc) and not world_threads.recent_closed(world, npc)
            and not npc.get("caller_of") and not place.get("inner_of")  # sent with a message, or the master of the house
            and _percent(world, npc.get("id"), "closed") < CLOSED_PERCENT)


def _first_sentence(text: Any, limit: int) -> str:
    if not isinstance(text, str) or not text.strip():
        return ""
    return _SENTENCE_END.split(text.strip(), 1)[0][:limit].rstrip()


def _lower(text: str) -> str:
    return text.replace("İ", "i").replace("I", "ı").lower()


def _roles_at(world: dict[str, Any], place_id: str) -> str:
    """Roles of the people standing at a place, never their names: 'bir demirci, iki muhafız'."""
    counts: dict[str, int] = {}
    for person in world.get("npcs") or []:
        role = person.get("role") if isinstance(person, dict) and person.get("location") == place_id else None
        if isinstance(role, str) and role.strip():
            counts[_lower(role.strip())] = counts.get(_lower(role.strip()), 0) + 1
    return ", ".join(f"{_NUMBERS.get(n, 'birkaç')} {role}" for role, n in sorted(counts.items()))


_SETTLEMENT_NOUNS = {"city": "kent", "şehir": "kent", "town": "kasaba", "kasaba": "kasaba", "village": "köy", "köy": "köy"}


def _town_item(world: dict[str, Any], settlement_id: str) -> dict[str, Any] | None:
    record = world.get("locations", {}).get(settlement_id)
    if not isinstance(record, dict):
        return None
    text = _first_sentence(record.get("town_portrait"), TOWN_TEXT) or _first_sentence(record.get("description"), TOWN_TEXT)
    if not text and isinstance(record.get("name"), str) and record["name"].strip():
        noun = _SETTLEMENT_NOUNS.get(_lower(str(record.get("type") or "")), "yerleşim")
        text = f"{record['name'].strip()}: bu çevrenin bağlı olduğu {noun}."
    return {"kind": "town", "text": text, "location_id": settlement_id, "thread_id": None} if text else None


def _places(world, settlement_id, npc):
    seen = npc.get("location")
    share = world_threads.catalog().get("place_coverage", 80)
    for place_id, record in world.get("locations", {}).items():
        if (
            not isinstance(record, dict) or record.get("parent_location_id") != settlement_id
            or record.get("hidden") or place_id == seen or not isinstance(record.get("name"), str)
        ):
            continue
        spec = local_places.PLACE_KINDS.get(record.get("place_kind"))
        noun = spec["noun"] if spec else ("han" if record.get("scene_kind") == "tavern" else None)
        if noun and _percent(world, npc.get("id"), place_id) < share:
            text = f"{record['name']} ({noun})"
            about = _first_sentence(record.get("description"), PLACE_TEXT)
            if about:
                text += f": {about}"
            issue = _first_sentence(record.get("local_issue"), ISSUE_TEXT).rstrip(".")
            if issue:
                text += f"; dert: {issue}"
            roles = _roles_at(world, place_id)
            if roles:
                text += f"; orada: {roles}"
            yield {"kind": "place", "text": text, "location_id": place_id, "thread_id": None}


def _own_past(world: dict[str, Any], npc: Any) -> set[str]:
    """What ended on this person's own doorstep: theirs to tell as their own, never as talk they picked up."""
    return {thread["thread_id"] for thread in world_threads.recent_closed(world, npc)}


def _news_first(world: dict[str, Any], thread_id: Any) -> tuple[bool, bool]:
    """What the player has not heard yet, and work before trouble: what someone would pass on to a stranger."""
    thread = world_threads.by_id(world, thread_id) or {}
    return thread.get("heard_turn") is not None, thread.get("type") == "trouble"


def posted_work(world: dict[str, Any]) -> list[Thread]:
    """Paid work nobody has taken in this town, what is new to the player first."""
    settlement = _settlement(world)
    jobs = [t for t in world_threads.active(world, settlement) if t["type"] != "trouble"] if settlement else []
    return sorted(jobs, key=lambda thread: thread.get("heard_turn") is not None)


def hear_of(world: dict[str, Any], thread: Thread) -> None:
    """The player now knows this public matter and where it is, however the words reached them."""
    world_threads.mark_heard(thread, int((world.get("flags") or {}).get("turn_index", 0) or 0))
    world_threads.note_heard_names(world, thread["public_line"])
    place = world.get("locations", {}).get(thread["place_id"]) or {}
    npc_statements.overheard_place(world, thread["place_id"], place.get("name", ""))


def read_board(world: dict[str, Any]) -> str | None:
    """A town's notices are its real open work, in the street's own words, and reading them is hearing them."""
    import bound_text
    jobs = posted_work(world)[:BOARD_LINES]
    for thread in reversed(jobs):  # the first of them is the newest thing heard, so 'oraya' means it
        hear_of(world, thread)
    notice = bound_text.post_notice_once(world, _settlement(world))
    lines = [*(thread["public_line"] for thread in jobs), *([notice] if notice else [])]
    return world_threads._fill(world_threads.job_lines("text", "board") or "{lines}", lines=" / ".join(lines)) if lines else None


_LOOKS_AT = re.compile(r"\b(?:bak|oku|incele|goz at|ne yaz)")


def board_turn(session: Any, text: Any) -> dict[str, Any] | None:
    """Looking at the town's notices answers for itself, whoever stands near; the screen said they are there."""
    import grounded_action
    world = session.world_state
    if not isinstance(text, str) or world.get("combat", {}).get("active") or not _settlement(world):
        return None
    folded = world_threads._folded(text)
    if grounded_action._detail_in(folded.split()) not in grounded_action._BOARD_WORDS or not _LOOKS_AT.search(folded):
        return None
    world_threads.ensure(world)
    shown = read_board(world)
    if shown is None:
        return None
    turn_close.advance(world)
    turn_close.record_exchange(session.messages, text, shown)
    return {"messages": session.messages, "narration": shown, "model_calls": 0,
            "action_result": {"action": "read_board", "status": "resolved", "success": True,
                              "state_changes": ["world_threads"], "direct_response": shown}}


def board_hint(world: dict[str, Any]) -> str | None:
    """Standing in the street with new work posted: it catches the eye once a day."""
    import campaign_time
    if world.get("location") != _settlement(world) or not any(t.get("heard_turn") is None for t in posted_work(world)):
        return None
    flags = world.setdefault("flags", {})
    day = (campaign_time.public_time(world) or {}).get("day_index") if world.get("campaign_time") else 0
    if flags.get("board_hint_day") == day:
        return None
    flags["board_hint_day"] = day
    return world_threads.job_lines("text", "board_hint")


def notice_at(world: dict[str, Any], place_id: Any) -> str | None:
    """Walking up to a place with work to give: the paper on its door, the once."""
    thread = next((t for t in world_threads.owned(world) if t.get("place_id") == place_id and t["status"] == "open"
                   and t["type"] != "trouble"), None)
    if thread is None:
        return None
    world_threads.mark_heard(thread, int((world.get("flags") or {}).get("turn_index", 0) or 0))
    return world_threads._fill(world_threads.job_lines("text", "door_notice") or "{paper}", paper=thread["public_line"])


def public_knowledge(world: dict[str, Any], npc: Any) -> list[dict[str, Any]]:
    """At most ten short things this person knows, within 1500 bytes. Writes nothing."""
    settlement_id = _settlement(world)
    state = world_threads.view(world)
    if not isinstance(npc, dict) or not settlement_id or state is None or is_closed_mouthed(world, npc):
        return []
    share = _coverage(npc)
    threads = []
    for thread in world_threads.active(world, settlement_id):
        own = thread["place_id"] == npc.get("place_role_of") or thread["place_id"] == npc.get("location")
        if own or _percent(world, npc.get("id"), thread["thread_id"]) < share:
            threads.append({"kind": "thread", "text": thread["public_line"], "location_id": thread["place_id"],
                            "thread_id": thread["thread_id"]})
    threads.sort(key=lambda item: (*_news_first(world, item["thread_id"]), _percent(world, npc.get("id"), "order", item["thread_id"])))
    if not threads:  # a street where nobody has heard a thing is the dead end that stopped play
        lead = min(world_threads.active(world, settlement_id), default=None,
                   key=lambda thread: (*_news_first(world, thread["thread_id"]), _percent(world, npc.get("id"), "lead", thread["thread_id"])))
        if lead is not None:
            threads.append({"kind": "thread", "text": lead["public_line"], "location_id": lead["place_id"],
                            "thread_id": lead["thread_id"]})
    gone = []
    now = world_threads._now(world)
    lines = world_threads.catalog().get("gone_lines") or {}
    own_past = _own_past(world, npc)
    for thread in state["history"]:
        place = world.get("locations", {}).get(thread["place_id"])
        line = lines.get(thread["status"])
        if (
            line and isinstance(place, dict) and thread["thread_id"] not in own_past
            and thread["settlement_id"] == settlement_id and now - (thread.get("closed_at") or 0) < GONE_WINDOW
            and (_percent(world, npc.get("id"), thread["thread_id"]) < share or thread["place_id"] == npc.get("location"))
        ):
            gone.append({"kind": "news", "text": world_happenings.line_of(state, thread) or line.replace(
                "{place}", place["name"]).replace("{who}", thread.get("filled_by_name") or "başkası"),
                         "location_id": thread["place_id"], "thread_id": thread["thread_id"]})
    rumours = town_rumours.rumour_for(world, npc, settlement_id, lambda *parts: _percent(world, *parts),
                                      {item["thread_id"] for item in threads})
    known, size = [], 0
    town = _town_item(world, settlement_id)
    own = town_rumours.own_spoken(world, npc, settlement_id)  # what this person said aloud is the last thing they forget
    for item in (*([town] if town else []), *own, *threads, *gone, *(r for r in rumours if r not in own), *_places(world, settlement_id, npc)):
        cost = len(item["text"].encode("utf-8"))
        if len(known) < MAX_ITEMS and size + cost <= MAX_BYTES:
            known.append(item)
            size += cost
    return known


def place_of_person(world: dict[str, Any], name: Any) -> dict[str, Any] | None:
    """Where a person the threads name can be found, by their reserved name."""
    wanted = npc_statements.fold(name)
    for thread in world_threads.owned(world):
        for who, place_id in ((thread.get("owner_name"), thread.get("place_id")),
                              (thread.get("recipient_name"), thread.get("target_place_id"))):
            if who and wanted and npc_statements.fold(who) == wanted:
                place = world.get("locations", {}).get(place_id)
                return place if isinstance(place, dict) else None
    return None


def person_named_in(world: dict[str, Any], text: Any) -> str | None:
    """A person the threads name, said in these words ("Özpil nerede?", "Özpil'i arıyorum"), by their reserved name."""
    said = npc_statements.fold(text)
    for thread in world_threads.owned(world):
        for who in (thread.get("owner_name"), thread.get("recipient_name")):
            name = npc_statements.fold(who)
            for found in re.finditer(rf"\b{re.escape(name)}(\w*)", said) if name else ():
                if npc_statements._CASE_TAIL.match(found.group(1)):
                    return who
    return None


def _name_of(world: dict[str, Any], place_id: Any) -> str:
    place = world.get("locations", {}).get(place_id)
    return place.get("name", "") if isinstance(place, dict) else ""


def _brush_off_place(world: dict[str, Any], npc: dict[str, Any]) -> str:
    """The one place this person sends people to, always the same; no details come with it."""
    threads = world_threads.active(world, _settlement(world))
    if not threads:
        return ""
    chosen = min(threads, key=lambda thread: _percent(world, npc.get("id"), "send", thread["thread_id"]))
    return _name_of(world, chosen["place_id"])


def _tone(world, npc):
    score = relationships.score(world, npc.get("id"))
    shared = world_threads.job_lines("shared") or {}
    return shared.get("cold", "") if score <= -1 else shared.get("warm", "") if score >= 1 else ""


def _offerable(world, npc):
    """The one job or trouble this person could put to the player now; none while another is running."""
    jobs = world_threads.jobs_of(world, npc)
    if any(thread["status"] in {"offered", "accepted"} for thread in jobs):
        return None
    return next((t for t in jobs if t["status"] in world_threads.PUBLIC), None)


def _lines_for(world, thread, npc, decision):
    shared = world_threads.job_lines("shared") or {}
    status = thread["status"]
    if isinstance(decision, str) and decision.startswith("pay_") and status != "done":
        return [shared.get(decision, "")]
    if decision == "busy":
        return [shared.get("busy", "")]
    if decision == "withdraw_unclear":
        return [shared.get("withdraw_unclear", "")]
    if decision == "come_at_night":
        return [shared.get("come_at_night", "")]
    if decision == "questioning_terms":
        return [world_threads._fill(shared.get("questioning_terms", ""), pay_text=world_threads.pay_text(thread),
                                    timing_text=world_threads.timing_text(thread))]
    if status == "expired" and thread.get("accepted_at") is not None:
        return [world_threads.status_line(world, thread, "called_off")]
    if status in {"accepted", "declined", "done", "failed", "abandoned"} or (
            status == "expired" and thread.get("declined_turn") is None):
        line = world_threads.status_line(world, thread, status)
        extra = []
        if status == "accepted" and thread.get("type") == "errand":
            extra.append(_parcel_line(world, thread))
        if status == "declined" and shared.get("repeat_decline") != line:
            extra.append(shared.get("repeat_decline", ""))
        return [line, *extra]
    if status == "filled_by_other":
        return [world_threads.status_line(world, thread, "filled")]
    if status == "fired":
        return [world_threads.status_line(world, thread, "fired")]
    if status == "expired" and thread.get("declined_turn") is not None:
        return [world_threads.status_line(world, thread, "declined_unfilled")]
    if status == "offered":
        return [shared.get("unclear", "")]
    return []


def _parcel_line(world, thread):
    noun = thread.get("item_noun") or "paket"
    from adventure import dialogue_jobs
    held = dialogue_jobs.holds_parcel(world, thread)
    return f"{noun.capitalize()} şu an {'oyuncunun elinde' if held else 'sende, henüz vermedin'}."


def _matter_note(world, npc, decision):
    """The person a trouble comes down to knows what the player has come about, and what came of it."""
    shared = world_threads.job_lines("shared") or {}
    settled = (decision or {}).get("decision") == "matter_settled"
    thread = world_threads.by_id(world, decision.get("thread_id")) if settled else next(
        iter(world_threads.matters_with(world, npc)), None)
    if thread is None:
        return ""
    line = shared.get("matter_settled" if settled else "matter_open", "")
    return " " + world_threads._fill(line, owner=thread.get("owner_name") or "", what=thread["public_line"])


def _job_note(world, npc, decision):
    """Where this person's work stands, for them to say. Python decided all of it already."""
    shared = world_threads.job_lines("shared") or {}
    if (decision or {}).get("decision") == "matter_settled":
        return ""  # the job was someone else's; the note on the matter says all of it
    awaited = world_threads.deliveries_to(world, npc)
    if awaited:
        noun = awaited[0].get("item_noun") or "paket"
        return " " + world_threads._fill(shared.get("awaiting", ""), item=noun, owner=awaited[0].get("owner_name") or "")
    late = world_threads.late_parcels(world, npc)
    for thread in late:
        if thread.get("recipient_npc_id") == npc.get("id"):
            return " " + world_threads._fill(shared.get("too_late", ""), item=thread.get("item_noun") or "paket",
                                             owner=thread.get("owner_name") or "")
    received = world_threads.delivered_to(world, npc)
    if received:
        noun = received[-1].get("item_noun") or "paket"
        broken = " Mührü kırıktı, sen de ücreti yarıya indirdin; bunu unutmadın." if received[-1].get("seal_broken") else ""
        return (f" Karşındaki kişi {received[-1].get('owner_name') or 'birinin'} gönderdiği {noun} sana teslim etti; "
                f"bunu biliyorsun, inkâr etme.{broken}")
    if not isinstance(npc, dict) or not npc.get("place_role_of"):
        return shared.get("no_job", "")
    decided = world_threads.by_id(world, (decision or {}).get("thread_id"))
    jobs = world_threads.jobs_of(world, npc)
    if decided is not None and decided["status"] in world_threads.PUBLIC:
        decided = None  # talked about, not yet offered: the note below covers it
    chosen = decided or next((t for t in jobs if t["status"] in {"accepted", "offered", "declined"}), None)
    tone = _tone(world, npc)
    lines = []
    if (decision or {}).get("decision") == "paid":
        lines = [world_threads._fill(shared.get("paid", ""), amount=decision.get("paid_cp"))]
    elif chosen is not None:
        lines = _lines_for(world, chosen, npc, (decision or {}).get("decision"))
    elif (past := world_threads.recent_closed(world, npc)):
        lines = _lines_for(world, past[0], npc, None)
    available = _offerable(world, npc)
    if available is not None and chosen is None and available["type"] != "trouble":
        mood = world_threads.owner_mood(world, available, npc)
        if mood == "no":
            lines.append(shared.get("unwilling", ""))
        elif mood == "wary":
            lines.append((vouching.needs_word(world, available, npc) and vouching.wary_line(world, available))
                         or shared.get("wary_stranger", ""))
        else:
            lines.append(
                f"Bu senin kendi işin: {available['owner_line']} Sorulursa ücreti ve süreyi aynen söyle; "
                "kabul edip etmemek onun kararı. Peşin para verme."
            )
    if late:
        lines.append(world_threads._fill(shared.get("parcel_out", ""), item=late[0].get("item_noun") or "paket"))
    for thread in owned_threads(world, npc):
        if thread.get("type") == "trouble" and thread["status"] in world_threads.PUBLIC:
            door = vouching.wary_line(world, thread) if vouching.needs_word(world, thread, npc) else None
            lines.append(("" if door in lines else door) if door else
                         f"Bu senin kendi meselen: {thread['owner_line']} {shared.get('trouble', '')} {shared.get('trouble_help', '')}")
            break
    if not lines:
        lines.append(shared.get("no_job", ""))
    return " " + " ".join(line for line in lines if line) + tone


@lru_cache(maxsize=1)
def _role_profiles() -> tuple[dict[str, Any], dict[str, Any]]:
    try:
        mapping = name_catalog.mapping(name_catalog.CATALOG_DIR)
        roles = json.loads((name_catalog.CATALOG_DIR / "npc_roles.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        _LOG.warning("The role profiles could not be read.")
        return {}, {}
    return mapping["role_profiles"]["roles"], {item["id"]: item for item in roles["items"]}


def role_note(world: dict[str, Any], npc: dict[str, Any]) -> str:
    """What this person's work lets them know and what it does not. Bounds speech, adds no fact."""
    table, profiles = _role_profiles()
    chosen = table.get(npc_statements.fold(npc.get("role") or ""))
    if not chosen:
        return ""
    profile = profiles[chosen[_percent(world, npc.get("id"), "role") % len(chosen)]]
    return (f" İşin gereği bildiğin konular: {'; '.join(profile['known_topics'])}."
            f" Bilmediğin konular: {'; '.join(profile['unknown_topics'][:2])}."
            " Bunlar sorulursa ayrıntı uydurma; kimin ya da nerenin bilebileceğini söyle."
            " Kentin genel hâli bunlara girmez.")


def speech_keys(world: dict[str, Any], npc: Any) -> dict[str, dict[str, Any]]:
    """The listed items by the key the prompt shows (k1, k2, ...). Writes nothing; same order as ``public_knowledge``."""
    return {f"k{number}": item for number, item in enumerate(public_knowledge(world, npc), 1)}


def speech_note(world: dict[str, Any], npc: Any, decision: dict[str, Any] | None = None) -> str:
    """Plain lines for this person's prompt; empty when the town is not in play here."""
    if not isinstance(npc, dict) or world_threads.view(world) is None or not _settlement(world):
        return ""
    job = _job_note(world, npc, decision)
    if job and not job.startswith(" "):
        job = " " + job
    job = vouching.house_note(world, npc) + job  # ahead of the work: what comes last is what a small model answers with
    job += (world_happenings.waiting_note(world, npc) + vouching.speaker_note(world, npc)
            + world_happenings.link_note(world, npc)
            + _matter_note(world, npc, decision))
    if is_closed_mouthed(world, npc):
        # Unhelpful is a character; a whole street with nothing to say is the dead end that stopped play.
        place = _brush_off_place(world, npc)
        return (
            " Kentte olan biteni yabancılarla konuşmak istemiyorsun: sorulursa kendi tavrınla kısa kes."
            + (f" En fazla, başından savmak için {place} tarafına sormasını söyleyebilirsin; ne olduğunu anlatma."
               if place else "")
            + " Başka kimseyi ve hiçbir başka yeri adıyla anma."
            + " Aynı savma gerekçesini bir kez söyle; son sözlerinde söylediysen yinelemek yerine kısa kes."
            + job
            + role_note(world, npc)
        )
    import heard_rumours  # heard_rumours imports this module, so the import waits for the call
    keyed = speech_keys(world, npc)
    known = list(keyed.values())
    lines = []
    if known:
        listed = " / ".join(f"{key}: {item['text']}" for key, item in keyed.items())
        lines.append(
            f" Kentte duyduğun ve bildiğin şeyler: {listed}. Sana iş, olan biten ya da bir yer sorulursa "
            "bunlardan uygun olanı kendi sözlerinle aktar; yer ve kişi adlarını aynen kullan, kesin bilmediğini "
            "duyduğun kadarıyla söyle. Sorulmadıkça sayıp dökme."
        )
    else:
        lines.append(" Kentte iş veya olan bitene dair bir şey duymadın; sorulursa çıplak bir “bilmiyorum” deme, "
                     "kimin ya da nerenin bilebileceğini söyle (hancı, muhafız, pazar gibi; "
                     + ("yeni kişi ya da iş adı uydurmadan)." if heard_rumours.lane_enabled() else "yeni ad uydurmadan)."))
    lines.append(world_happenings.speech_line(world, npc, {item["thread_id"] for item in known if item["kind"] == "news"}
                                              | _own_past(world, npc)))
    lines.append(" Bunların dışında kişi ya da iş adı uydurma; yer ya da iz adı verebilirsin, adını konuşmanda açıkça söyle."
                 if heard_rumours.lane_enabled() else " Bunların dışında kişi, yer veya iş adı uydurma.")
    lines.append(job)
    lines.append(role_note(world, npc))
    return "".join(lines)


def promise_note(world: dict[str, Any], npc: Any) -> str:
    """The ids this person may name in a reply's commitment field, and what they already gave their word on."""
    if not isinstance(npc, dict):
        return ""
    shared = world_threads.job_lines("shared") or {}
    jobs = [f"{t['thread_id']} ({t['status']}, {world_threads.pay_text(t)})"
            for t in world_threads.jobs_of(world, npc) if t["status"] in {*world_threads.PUBLIC, "offered", "accepted"}]
    promises = [str(c.get("terms") or c.get("quote") or "")[:120]
                for c in npc_statements.open_commitments(world, npc_id=npc.get("id"))][-3:]
    lines = [shared.get("commitment_rule", "")]
    if jobs:
        lines.append(world_threads._fill(shared.get("listed_jobs", ""), jobs="; ".join(jobs)))
    parcels = [f"parcel:{quest_id} ({t.get('item_noun') or 'paket'})" for t in world_threads.jobs_of(world, npc)
               if t["status"] == "accepted" and (quest_id := t.get("quest_id"))]
    if parcels:
        lines.append(world_threads._fill(shared.get("listed_parcels", ""), parcels="; ".join(parcels)))
    if promises:
        lines.append(world_threads._fill(shared.get("own_promises", ""), promises=" / ".join(promises)))
    named = world_happenings.who_can_be_named(world, npc)
    lines.append(world_threads._fill(shared.get("listed_threats", ""),
                                     jobs="; ".join(f"{row['id']} ({row['name']})" for row in named["jobs"]) or "yok",
                                     people="; ".join(f"{row['id']} ({row['name']})" for row in named["people"]) or "yok"))
    return " " + " ".join(line for line in lines if line)


def money_decided_note(decision: Any) -> str:
    """What Python already did about the money, last in the prompt, where a small model weighs it most."""
    kind = (decision or {}).get("decision") if isinstance(decision, dict) else None
    line = (world_threads.job_lines("shared") or {}).get(kind) if isinstance(kind, str) and kind.startswith("pa") else None
    return " " + world_threads._fill(line, amount=decision.get("paid_cp")) if line else ""


def said_before_note(world: dict[str, Any], npc: Any, stock: tuple[str, ...]) -> str:
    """This person's own recorded words, so they answer for them. A canned refusal is not something they said."""
    if not isinstance(npc, dict):
        return ""
    said = [str(entry.get("text", ""))[:160] for entry in npc_statements.view(world)["statements"].get(npc.get("id"), [])]
    said = list(dict.fromkeys(line for line in said if line and not any(line in canned for canned in stock)))[-6:]
    if not said:
        return ""
    line = (world_threads.job_lines("shared") or {}).get("said_before", "")
    return " " + world_threads._fill(line, lines=" / ".join(said))


def job_reply(world: dict[str, Any], decision: Any) -> str | None:
    """A person's own short word on the money when no model reply could be used."""
    kind = (decision or {}).get("decision") if isinstance(decision, dict) else None
    lines = world_threads.job_lines("fallback", kind) if isinstance(kind, str) else None
    if not lines:
        return None
    return lines[_percent(world, decision.get("thread_id"), kind, world_threads._now(world)) % len(lines)]


_SENTENCE_END = re.compile(r"(?<=[.!?…])\s+")
_DIGITS = re.compile(r"\d+$")


def _money_words() -> dict[str, frozenset[str]]:
    data = world_threads.catalog().get("money_speech") or {}
    return {name: frozenset(world_threads._folded(item) for item in items) for name, items in data.items()}


def _figure_before(words: list[str], at: int) -> int | None:
    """The amount spoken right before the unit at this position; None when there is none."""
    ones, tens = world_threads._NUMBER_ONES, world_threads._NUMBER_TENS
    if at and _DIGITS.match(words[at - 1]):
        return int(words[at - 1])
    total, back = 0, at - 1
    if back >= 0 and words[back] in ones and words[back]:
        total += ones.index(words[back])
        back -= 1
    if back >= 0 and words[back] in tens and words[back]:
        total += tens.index(words[back]) * 10
    return total or None


def _names_coin(words: list[str], table: dict[str, frozenset[str]]) -> bool:
    """D-254: 'masanın altına' is no gold, as in `pocket`; 'on altına' is."""
    import pocket
    return any(word.startswith(tuple(table["coin"])) and not pocket.under_it(words, at) for at, word in enumerate(words))


def names_coin(text: Any) -> bool:
    """True when the text names a coin ('50 gümüş', 'beş bakır', 'yüz sikke'): a price or sum, whatever the verb."""
    table = _money_words()
    return bool(table) and isinstance(text, str) and _names_coin(world_threads._folded(text).split(), table)


def _unbacked(sentence: str, table: dict[str, frozenset[str]], allowed: set[int], moved: bool) -> bool:
    """The sentence promises money nothing stands behind, or hands over coin that did not move."""
    words = world_threads._folded(sentence).split()
    has_coin = _names_coin(words, table)
    if has_coin and not moved and _hands_money(sentence, table):
        return True
    if not set(words) & table["promises"]:
        return False
    figures = [_figure_before(words, at) for at, word in enumerate(words) if word.startswith(tuple(table["units"]))]
    return any(figure is not None and figure not in allowed for figure in figures)


def without_unbacked_money(text: Any, *, allowed: set[int] | None = None, moved: bool = False) -> str:
    """Repair, never refusal: only the sentences that claim money Python did not move go."""
    if not isinstance(text, str) or not text.strip():
        return text
    table = _money_words()
    if not table:
        return text
    import pocket
    return pocket.without_sentences(text, lambda part: _unbacked(part, table, allowed or set(), moved))


# D-266: after 'al/tut/işte/buyur', only words that go with handing ('Al bakalım', 'Al, senin olsun', 'Tut şunu').
_HANDING_REST = frozenset({"bakalim", "sunu", "bunu", "sunlari", "bunlari", "hadi", "haydi", "senin", "sizin", "olsun",
                           "sana", "size", "iste", "al", "alin", "tut", "buyur", "buyurun"})


_EN_OPENERS = frozenset({"here", "take"})  # D-289: 'Here, take twenty gold.'
_EN_METALS = frozenset({"gold", "silver"})  # D-291: 'Al, birkaç gold.' names no figure and no Turkish coin word
_YOURS = frozenset({"senin", "sizin", "yours"})  # D-289: 'Yirmi altın senin.' hands with no verb


def _hands_money(sentence: str, table: dict[str, frozenset[str]]) -> bool:
    """A handing verb ('uzatıyorum', 'sayıyor'); or an opener ('al', 'tut', 'işte', 'buyur') that names a sum, coin or
    the purse, whatever else it says (reviews: reading a 'no' or an 'işte bu yüzden' explanation leaked handings, so
    over-removing is the safe side, as on main), or stands with handing words only. Kept: an opener naming no money or
    purse ('Tut dilini', 'Al başını git')."""
    words = world_threads._folded(sentence).split()
    if not words:
        return False
    if set(words) & table["hands_any"]:
        return True
    # D-291: a later clause that opens with a handing word is read on its own, and only when it names money itself.
    clauses = [world_threads._folded(piece).split() for piece in re.split(r"[,;]", sentence)]
    if any(_yours(piece, table) for piece in clauses):
        return True
    return _opens_a_handing(words, table) or any(_opens_a_handing(piece, table, later=True) for piece in clauses[1:] if piece)


def _yours(words: list[str], table: dict[str, frozenset[str]]) -> bool:
    """D-289: 'Yirmi altın senin.' (a figure, a unit, then 'senin' closing the clause, 'olsun' allowed)."""
    import front_proposal
    return any(word.startswith(tuple(table["units"])) and front_proposal._number_before(words, at) is not None
               and words[at + 1:at + 2] and words[at + 1] in _YOURS and words[at + 2:] in ([], ["olsun"])
               for at, word in enumerate(words))


def _opens_a_handing(words: list[str], table: dict[str, frozenset[str]], later: bool = False) -> bool:
    if words[0] not in table["hands_first"] | _EN_OPENERS:
        return False
    import front_proposal
    if front_proposal._coin_said(words) is not None:
        return True  # a sum named is never let through, whatever else the sentence says
    if _names_coin(words, table) or any(word.startswith("kese") or word in _EN_METALS for word in words):
        return True
    return not later and words[0] not in _EN_OPENERS and all(word in _HANDING_REST for word in words[1:])


def _without_handing(text: Any) -> Any:
    """A coin ask that moved nothing (D-166): the sentences that hand money over leave the line ('Al bakalım')."""
    table = _money_words()
    if not isinstance(text, str) or not text.strip() or not table:
        return text
    import pocket
    return pocket.without_sentences(text, lambda part: _hands_money(part, table))


def _without_other_sum(text: Any, moved: int) -> Any:
    """D-267: after a payment, a sentence that hands a sum other than the one that moved leaves the line; the sum
    the line speaks decides, not the model's proposed figure. A sentence that hands the moved sum stays. Review: with
    no figure, a handing that names silver or gold goes too ('Al, bir avuç altın'); the engine's note counts copper."""
    table = _money_words()
    if not isinstance(text, str) or not text.strip() or not table:
        return text
    import front_proposal
    import pocket

    def other(sentence: str) -> bool:
        words = world_threads._folded(sentence).split()
        said = front_proposal._coin_said(words, every=True)
        if said is None:
            said_metal = any(word.startswith(("gumus", "altin")) and not pocket.under_it(words, at)
                             or word in _EN_METALS for at, word in enumerate(words))
            return said_metal and _hands_money(sentence, table)
        return said != moved and _hands_money(sentence, table)
    return pocket.without_sentences(text, other)


def _asked_cp(player_text: Any, cap: int) -> int:
    """The sum a coin ask moves: the cap, or the smaller sum the line names.

    D-268: a sum under one copper ('yarım bakır') asks for the smallest coin. D-289: '0 bakır' asks for nothing."""
    import front_proposal
    words = living_world.normalize_text(str(player_text or "")).split()
    if any(word.startswith(tuple(front_proposal._COIN_UNITS)) and front_proposal._number_before(words, at) == 0
           for at, word in enumerate(words)):
        return 0
    asked = front_proposal._coin_said(words)
    return min(max(asked, 1), cap) if type(asked) is int else cap


def money_backed_by(world: dict[str, Any], npc: Any) -> set[int]:
    """The figures this person really has behind them: the terms of their own jobs."""
    backed: set[int] = set()
    for thread in (*world_threads.jobs_of(world, npc), *world_threads.recent_closed(world, npc)):
        terms = thread.get("terms") or {}
        for figure in (terms.get("pay"), world_threads._day_wage(thread) if thread.get("type") == "hiring" else None):
            if type(figure) is int:
                backed.add(figure)
    return backed


_PROPOSAL_KINDS = frozenset({"job_offer", "job_accepted", "pay", "give", "escort", "show", "meet", "help"})


def read_proposal(raw: Any) -> dict[str, Any] | None:
    """The reply's optional field, kept only as far as it says something Python can check."""
    if not isinstance(raw, dict) or raw.get("kind") not in _PROPOSAL_KINDS:
        return None
    amount = raw.get("amount_cp")
    return {"kind": raw["kind"], "thread_id": raw.get("thread_id") if isinstance(raw.get("thread_id"), str) else "",
            "item": raw.get("item") if isinstance(raw.get("item"), str) else "",
            "amount_cp": amount if type(amount) is int and amount > 0 else 0,
            "terms": raw["terms"][:160] if isinstance(raw.get("terms"), str) else ""}


def _named_job(world, npc, thread_id, statuses):
    """The listed job the reply means; with no usable id, the one job it can only mean."""
    jobs = [t for t in world_threads.jobs_of(world, npc) if t["status"] in statuses]
    named = next((t for t in jobs if t["thread_id"] == thread_id), None)
    return named or (jobs[0] if not thread_id and len(jobs) == 1 else None)


def _named_trouble(world, npc, thread_id):
    """A trouble needs no spoken terms before someone can step into it."""
    return next((t for t in world_threads.jobs_of(world, npc) if t["thread_id"] == thread_id and t["type"] == "trouble"
                 and t["status"] in world_threads.PUBLIC), None)


def _settle_offer(world, npc, proposal, spoken, *, allowed):
    """A real job put to the player: its real terms stand on the line, and the record follows from them."""
    thread = _offerable(world, npc)
    if thread is None or proposal["thread_id"] not in {"", thread["thread_id"]} or (
            world_threads.owner_mood(world, thread, npc) != "yes"):
        return spoken
    allowed.clear()
    allowed.update(money_backed_by(world, npc))
    spoken = without_unbacked_money(spoken, allowed=allowed)
    return spoken if _shows_terms(thread, spoken) or thread["owner_line"] in spoken else f"{spoken} {thread['owner_line']}".strip()


def tell_hidden_roll(settled: dict[str, Any]) -> None:
    """D-265: a coin ask's roll whose card has no slot on the turn (the turn holds its own skill check) is told as one
    line on the note, so a roll that decided money is never hidden."""
    card = settled.get("check") or {}
    if card.get("roll_in_note"):
        verdict = "başarılı" if card.get("success") else "başarısız"
        line = f"(Para isteği için İkna zarı: {card['dice']}, toplam {card['total']}, ZK {card['dc']}: {verdict}.)"
        settled["note"] = " ".join(part for part in (settled.get("note"), line) if part)


def settle_reply(world: dict[str, Any], npc: dict[str, Any], player_text: Any, raw: Any, spoken: str,
                 *, accept_job: Any, moved: int = 0, threat: Any = None, purchase: bool = False,
                 persuade: Any = None, stage: Any = None) -> dict[str, Any]:
    """Python's half of 'the model proposes': commit what checks out.

    moved: copper a gate already paid this turn. The result says what money stands behind
    the line, so whatever else it claims can be taken off it. Nothing here can stop the reply.
    purchase: the player's line was read as buying; a figure in the reply is a price then, never coin for the player.
    persuade: (dc, advantage) -> {"success", "card"?} or None, the Persuasion roll a coin ask takes (D-166); without
    it no coin is given. "check" in the result is the card of a fresh roll, for the turn to show.
    stage: the reply's stage direction; a coin ask cleans it as it cleans the spoken line (D-264), "stage" in the result.
    """
    proposal = read_proposal(raw)
    kind = proposal["kind"] if proposal else None
    allowed = money_backed_by(world, npc)
    world_happenings.threat_said(world, npc, threat)
    note = None
    check = None
    if moved:
        allowed.add(moved)
    if kind == "job_offer":
        spoken = _settle_offer(world, npc, proposal, spoken, allowed=allowed)
    elif kind == "job_accepted":
        thread = _named_job(world, npc, proposal["thread_id"], {"offered", "declined"})
        trouble = None if thread else _named_trouble(world, npc, proposal["thread_id"])
        if thread is not None and (world_threads.holds_a_yes(player_text, npc, thread)
                                   or world_threads.goes_to_the_work(player_text, thread)):
            accept_job(thread)
        elif trouble is not None and world_threads.steps_into(world, player_text, npc, trouble):
            world_happenings.put_forward(world, trouble, npc, trouble["owner_line"])
            accept_job(trouble)
            note = world_threads.what_it_takes(world, trouble)
    elif kind == "pay" and not moved:
        asked = world_threads.speaks_of_pay(player_text)
        thread = _named_job(world, npc, proposal["thread_id"], {"accepted"}) if asked else None
        moved, finished = world_threads.pay_day(world, thread) if thread is not None else (0, False)
        if moved:
            allowed.add(moved)
            note = world_threads.paid_line(moved, finished)
    elif kind == "give" and proposal["amount_cp"]:
        import shop_trade
        sale = shop_trade.is_vendor(world, npc) and (proposal["item"] or shop_trade.sells(world, npc, player_text))
        if not moved and not sale and not purchase and world_threads.asks_for_pay(player_text):
            # C5: the NPC pays from their own purse, so no card: the one owner moves it once, or nothing moves
            # (not here, or the purse is short). The note is built only from what was really applied.
            # D-166 (Kadir kararı 2026-11-15): asking for coin takes a Persuasion roll (guide 4.5, `influence`), and
            # the engine sets the sum from the purse and the attitude; the model's figure only stood for "give".
            # Only a line that asks for coin rolls (`asks_for_pay`); one that only speaks of money rolls nothing.
            import economic_actions
            import influence
            npc_id = str(npc.get("id"))
            cap = economic_actions.npc_gift_cap(world, npc_id)
            # The cap is a ceiling, not the sum: a smaller sum the player names is what moves.
            amount = _asked_cp(player_text, cap)
            if persuade is not None and influence.coin_willingness(world, npc_id, cap) == "hesitant":
                rolled = persuade(influence.dc(npc), influence.attitude(world, npc_id) == "friendly")
                if rolled is not None:
                    influence.note_coin_ask(world, npc_id)
                    check = rolled.get("card")
                if rolled is not None and rolled.get("success") is True:
                    given = economic_actions.npc_gift(economic_actions.EconomicState(world=world, character=None),
                                                      npc_id=npc_id, amount_cp=amount)
                    if given.status == "applied":
                        moved = given.net_debit_cp
                        allowed.add(moved)
                        note = world_threads.paid_line(moved, False)
                        # A line that hands another sum leaves; the note alone tells it (D-267: by the spoken sum).
                        spoken = _without_other_sum(spoken, moved)
                        stage = _without_other_sum(stage, moved)
            if persuade is not None and not moved:
                # The reply was written before the roll: when no coin moved, its handing leaves and the engine says so.
                spoken = _without_handing(spoken)
                stage = _without_handing(stage)
                note = world_threads.job_lines("text", "coin_ask_refused") or None
    elif kind in {"give", "escort", "show", "meet", "help"} and not proposal["item"]:
        npc_statements.commit(world, npc, kind, proposal["terms"], spoken, str(player_text or ""))
    return {"spoken": spoken, "note": note, "allowed": allowed, "moved": moved, "check": check, "stage": stage}


def asks_about_work(player_text: Any, thread: Mapping[str, Any]) -> bool:
    """'Bana iş ver', 'adam arıyormuşsun': the player brought up work, however they put it."""
    import local_dialogue
    if local_dialogue.personal_question_kind(player_text) == "local_work":
        return True
    table = world_threads.answer_table()
    words = world_threads._folded(player_text).split()
    return bool(set(words) & table.get("work_terms", frozenset()))


def _shows_terms(thread, text):
    terms = thread.get("terms") or {}
    return world_threads.figure_before(text, terms.get("pay"), "bakir") and (
        not terms.get("work_days") or world_threads.figure_before(text, terms.get("work_days"), ("gun", "gece")))


_WORK_REFUSED = re.compile(
    r"\b(?:is\s+yok|isim\s+yok|is\s+vermem|is\s+vermiyorum|ihtiyac\w*\s+yok|aradigim\s+yok|hayir|istemiyorum)\b")


def terms_to_add(world: dict[str, Any], npc: Any, player_text: Any, reply: Any,
                 asked_about_work: bool | None = None) -> str | None:
    """The owner's terms, when they were asked for the work and the reply left the figures out.

    asked_about_work: the model's reading of the line when there is one; None leaves it to the word table."""
    thread = _offerable(world, npc) if isinstance(npc, dict) else None
    if (thread is None or not isinstance(reply, str) or _shows_terms(thread, reply) or thread["owner_line"] in reply
            or _WORK_REFUSED.search(world_threads._folded(reply))  # D-242: a reply that turns the work down gets no terms
            or world_threads.owner_mood(world, thread, npc) != "yes"
            or not (asks_about_work(player_text, thread) if asked_about_work is None else asked_about_work)):
        return None
    return thread["owner_line"]


def _said_as_pay(thread, text):
    """Pay and days together cannot be chance; a lone figure needs a word that promises it."""
    return bool((thread.get("terms") or {}).get("work_days")) or bool(
        set(world_threads._folded(text).split()) & _money_words().get("promises", frozenset()))


def _open_offer(world, npc, shown_text, turn, job_talk, offer_talk):
    """An offer exists once its real terms were on screen, from the mouth of the one who owns the work."""
    line = shown_text.strip()[:400]
    for thread in world_threads.jobs_of(world, npc):
        if thread["status"] == "accepted" and job_talk:
            thread["job_line"] = line
        elif thread["status"] in {"offered", "declined"} and (
                offer_talk or _shows_terms(thread, shown_text) or world_threads.stays_on_the_offer(shown_text, thread)):
            thread.update(offer_line=line, offer_line_turn=turn)
    thread = _offerable(world, npc)
    if thread is None or not (thread["owner_line"] in shown_text or (
            _shows_terms(thread, shown_text) and (job_talk or _said_as_pay(thread, shown_text)))):
        return
    if world_threads.owner_mood(world, thread, npc, this_exchange=1) != "no":  # said aloud is said, however wary
        world_threads.mark_offered(world, thread, npc, shown_text, turn)


def fallback_line(world: dict[str, Any], npc: Any) -> str | None:
    """What this person says when no model reply could be used: a real lead, a place to ask, or nothing."""
    if isinstance(npc, dict) and _settlement(world) and is_closed_mouthed(world, npc):
        place = _brush_off_place(world, npc)  # D-247: even a closed mouth points somewhere real
        return f"Benden laf çıkmaz; {place} tarafına sor." if place else None
    known = public_knowledge(world, npc)
    lead = next((item for item in known if item["kind"] == "thread"), None)
    if lead:
        return f"Duyduğuma göre {lead['text']}"
    place = next((item for item in known if item["kind"] == "place"), None)
    if place:
        return f"Bir şey duymadım ama {_name_of(world, place['location_id'])} tarafına bir sor."
    return None


def _spoken_places(world, settlement_id, words):
    """Saved places of this town named outright in a reply, first spoken first."""
    found = []
    for place_id, record in world.get("locations", {}).items():
        if isinstance(record, dict) and record.get("parent_location_id") == settlement_id:
            name = npc_statements.fold(record.get("name", ""))
            at = words.find(name) if name else -1
            if at >= 0:
                found.append((at, place_id))
    return [place_id for _, place_id in sorted(found)]


def _mentioned(world, known, words):
    """The listed items this reply speaks of: by person, or a noun only one item fits."""
    hits = []
    state = world_threads.view(world) or {"threads": []}
    threads = {t["thread_id"]: t for t in state["threads"]}
    for item in known:
        thread = threads.get(item["thread_id"])
        person = npc_statements.fold(thread.get("owner_name")) if thread else ""
        if person and any(word.startswith(person) for word in words.split()):
            hits.append(item)
    if hits:
        return hits
    by_kind: dict[Any, list[dict[str, Any]]] = {}
    for item in known:
        by_kind.setdefault(world.get("locations", {}).get(item["location_id"], {}).get("place_kind"), []).append(item)
    for kind, items in by_kind.items():
        spec = local_places.PLACE_KINDS.get(kind)
        if spec and len({i["location_id"] for i in items}) == 1 and any(
                word.startswith(stem) for stem in spec["stems"] for word in words.split()):
            hits += items[:1]
    return hits


def _tells_outcome(item, thread, words):
    """The reply says how it ended: the news itself, who took it, or its own words. A place named alone says nothing."""
    listed = (world_threads.catalog().get("gone_words") or {}).get(thread["status"]) or ()
    who = npc_statements.fold(thread.get("filled_by_name"))
    return (npc_statements.fold(item["text"]) in words or bool(who and who in words)
            or bool({npc_statements.fold(word) for word in listed} & set(words.split())))


def _keep_heard_rumour(world: dict[str, Any], npc: dict[str, Any], item: dict[str, Any], turn: int) -> None:
    """A catalog rumour the person really passed on becomes a heard rumour with its own words (a false one stays false
    and the trouble behind it stays unheard); said again, the speaker is added, not a second entry."""
    settlement_id = _settlement(world)
    rumours = world.get("heard_rumours")
    rumours = rumours if isinstance(rumours, list) else []
    for entry in rumours:
        if isinstance(entry, dict) and entry.get("settlement_id") == settlement_id and entry.get("text") == item["text"]:
            speakers = entry.get("speakers") if isinstance(entry.get("speakers"), list) else [entry.get("said_by")]
            if npc.get("id") not in speakers:
                entry["speakers"] = [*speakers, npc.get("id")]
            return
    numbers = [int(e["id"][7:]) for e in rumours if isinstance(e, dict) and isinstance(e.get("id"), str) and e["id"][7:].isdigit()]
    rumours.append({"id": f"rumour_{max(numbers, default=0) + 1:03d}", "text": item["text"], "said_by": npc.get("id"),
                    "speakers": [npc.get("id")], "place_id": item["location_id"], "settlement_id": settlement_id,
                    "turn": turn})
    world["heard_rumours"] = rumours[-64:]


def note_mention(world: dict[str, Any], npc: Any, shown_text: Any, *, voiced: list[str] | None = None,
                 job_talk: bool = False, offer_talk: bool = False) -> None:
    """Tie what was just said to the real record it means, so the player can follow it.

    A listed thread or rumour is marked heard only when the reply carries its own words (``town_rumours.was_voiced``)
    and, when the model named what it passed on (``voiced``: keys k1..k10 or "none"), that key is among them. A place or
    a person named alone marks nothing."""
    if not isinstance(npc, dict) or not isinstance(shown_text, str):
        return
    try:
        if world_threads.view(world) is None:
            return
        words = npc_statements.fold(shown_text)
        keyed = speech_keys(world, npc)
        known = list(keyed.values())
        spoken = _spoken_places(world, _settlement(world), words)
        hits = _mentioned(world, known, words)
        turn = int((world.get("flags") or {}).get("turn_index", 0) or 0)
        for key, item in keyed.items():  # only the thread this line really carries, never another at the same place
            if item["kind"] == "news":  # how it ended is judged by ``_tells_outcome`` on the reply's own content
                reached = item in hits or item["location_id"] in spoken
            else:
                reached = town_rumours.was_voiced(world, item, words) and (voiced is None or key in voiced)
            if item["thread_id"] and reached:
                thread = world_threads.by_id(world, item["thread_id"])
                if thread is None:
                    continue
                if item["kind"] == "news":
                    if _tells_outcome(item, thread, words):
                        world_happenings.learned(world, thread)
                        world_threads.learn_outcome(world, thread)
                elif item["kind"] == "rumour":
                    _keep_heard_rumour(world, npc, item, turn)  # the words said, never the trouble's own line
                else:
                    world_threads.mark_heard(thread, turn)
        for thread in owned_threads(world, npc):
            if thread["type"] == "trouble" and world_threads.speaks_of_the_matter(shown_text, thread):
                world_threads.mark_heard(thread, turn)  # told by its owner, in whatever words
        _open_offer(world, npc, shown_text, turn, job_talk, offer_talk)
        if job_talk:
            for thread in world_threads.recent_closed(world, npc):
                world_threads.learn_outcome(world, thread)
        world_threads.note_heard_names(world, words)
        # A place said outright is what "oraya" means; a person only stands in for theirs.
        place_id = spoken[0] if spoken else (hits[0]["location_id"] if hits else None)
        if place_id:
            npc_statements.bind_said_place(world, npc, place_id, _name_of(world, place_id))
    except Exception:
        _LOG.exception("A town mention could not be tied to its record.")
