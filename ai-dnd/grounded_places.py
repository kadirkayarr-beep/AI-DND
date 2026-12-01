"""D-331: walking to a place the town lists or to a place kind it has not shown yet (moved out of grounded_action).

grounded_action imports this module at the top; this module imports grounded_action only inside functions."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

import local_places

if TYPE_CHECKING:
    from collections.abc import Callable

    from grounded_action import _Run


def _settlement(world: dict[str, Any]) -> str | None:
    import npc_statements
    return npc_statements._settlement(world)


def _town_places(world: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """The settlement's own places the player can walk to: not hidden, not outdoors, not a room behind a door."""
    settlement = _settlement(world)
    return {key: rec for key, rec in (world.get("locations") or {}).items()
            if isinstance(rec, dict) and settlement and rec.get("parent_location_id") == settlement
            and not rec.get("hidden") and not rec.get("outdoors") and not rec.get("inner_of")}


def searchable_kinds(session) -> list[dict[str, str]]:
    """D-331: the place kinds a player can walk to by their name that the town has not shown yet, as world knowledge
    for the front list (``kind:<kind>``). A kind the town already holds is a real place on the list instead."""
    import local_places
    world = session.world_state
    held = {value for rec in (world.get("locations") or {}).values()
            if isinstance(rec, dict) and rec.get("parent_location_id") == _settlement(world)
            for value in (rec.get("scene_kind"), rec.get("place_kind"))}
    kinds = [("tavern", "han"), *((key, spec["noun"]) for key, spec in local_places.PLACE_KINDS.items()
                                 if spec.get("stems") and not spec.get("outdoors"))]
    return [{"id": f"kind:{kind}", "name": f"{noun} (kasabada henüz görmediğin bir {noun})"}
            for kind, noun in kinds if kind not in held] if _settlement(world) else []


def known_places_question(session, player_input: str = "") -> str | None:
    """D-331: a walk that names nothing the town has asks which of the places the player can see.

    A line that names the place the player already stands in is answered "Zaten <place> içindesin." instead."""
    places = _town_places(session.world_state)
    here_id = session.world_state.get("location")
    if here_id in places and player_input:
        from grounded_action import _line_names_place
        if _line_names_place(session.world_state, player_input, places[here_id]) and places[here_id].get("name"):
            return f"Zaten {places[here_id]['name']} içindesin."
    names = [rec.get("name") for rec in places.values() if rec.get("name")]
    if not names:
        return None
    joined = names[0] if len(names) == 1 else f"{', '.join(names[:-1])} ve {names[-1]}"
    return f"Nereye gitmek istediğin belli değil. Bildiğin yerler: {joined}. Hangisine gidiyorsun?"


def _kind_walk_step(noun: str, kind: str) -> dict[str, Any]:
    """The step the old chain makes of "<noun>a gidiyorum" when no place of that kind is named (probe, seed 4401)."""
    from grounded_action import fold
    word = fold(noun)
    return {"verb": "go", "to_talk": False, "method": None, "negated": False, "attempt": False, "question": False,
            "reported": False, "condition": None, "condition_target": None, "manner_negated": [],
            "tokens": [word, "gidiyorum"], "goal_tokens": [word], "target": None, "named": False,
            "via_pronoun": False, "part": None, "ambiguous": [], "other": False, "detail": None,
            "place_noun": (noun, kind), "requires_open_place": False, "not_now": False, "outside": False,
            "foreign_object": None}


def _kind_places_unnamed(run: _Run, kind: str | None, text: str,
                         noun: str | None = None) -> list[dict[str, Any]]:
    """Return the places of the kind (of the noun) the line names none of."""
    from grounded_action import _name_hits, _places_of_kind, _settlement, fold
    settlement = _settlement(run.world)
    if not settlement or not kind:
        return []
    places = [run.world["locations"][lid]
              for lid in _places_of_kind(run, settlement, kind, noun=noun)]
    words = fold(text).split()
    if any(_name_hits(place, words) for place in places) or (
            local_places.resident_visit(run.world, settlement, text)):
        return []
    return places


def _unnamed_kind_places(run, kind: str | None, text: str) -> list[dict[str, Any]]:
    """Return the several places of the kind when the line names none of them, else none."""
    places = _kind_places_unnamed(run, None if kind == "generic" else kind, text)
    return places if len(places) > 1 else []


def _place_at_door(run: _Run, places: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Return the place of these the player stands at the door of, if any."""
    # run.memory would make the key: a deferred line must leave the world as it is
    near = (run.world.get("grounded_actions") or {}).get("near_target_id")
    door = str(near).removeprefix("venue-door:")
    return next((place for place in places if place["id"] == door), None)


def _bind_door_step(run: _Run, step: dict[str, Any], text: str,
                    cands: list[dict[str, Any]]) -> None:
    """Bind a bare walk to the place of its kind the player stands at the door of."""
    noun = step["place_noun"][0] if step["place_noun"] else None
    places = _kind_places_unnamed(run, _walk_kind(step), text, noun)
    door = _place_at_door(run, places)
    found = next((c for c in cands if door and c["kind"] == "place"
                  and c["id"] == door["id"]), None)
    if found:
        step.update(target=found, ambiguous=[], door_bound=True)  # a bound walk


def _rebind_to_door(run: _Run, text: str, target: dict[str, Any],
                    cands: Callable[..., list[dict[str, Any]]]) -> None:
    """Make the picked place the one the player stands at the door of."""
    record = target["record"]
    noun = record.get("generic_noun")
    kind = "generic" if noun else record.get("place_kind") or record.get("scene_kind")
    places = _kind_places_unnamed(run, kind, text, noun)
    door = _place_at_door(run, places)
    found = next((c for c in cands(run.session) if door and c["kind"] == "place"
                  and c["id"] == door["id"]), None)
    if found:
        target.update(found)


def _which_of_the_kind(run, kind: str | None, text: str) -> tuple[list[dict[str, Any]], str] | None:
    """D-299, D-610: the question when the line says only the kind word and the town holds several."""
    import local_places
    places = _unnamed_kind_places(run, kind, text)
    inside = next((place for place in places if place["id"] == run.here), None)
    if not places or _place_at_door(run, places) or (
            inside and local_places.goes_further_in(run.world, run.here, text)):
        return None  # at one's door: that one; inside one: "içeri" is its inner room
    options = [{"id": place["id"], "kind": "place", "label": place.get("name"), "record": place}
               for place in places]
    return options, local_places.which_place_question(places)


def _walk_kind(step: dict[str, Any]) -> str | None:
    """Return the kind a bare walk step means: its noun's kind, or the one kind it could not choose from."""
    if step["place_noun"]:
        return step["place_noun"][1]
    kinds = {c["record"].get("place_kind") or c["record"].get("scene_kind") for c in step["ambiguous"]}
    return next(iter(kinds)) if len(kinds) == 1 else None


def generic_walk_question(run, steps: list[dict[str, Any]], text: str,
                          cands: list[dict[str, Any]]):
    """D-610: a walk that says only a kind word, with several places of the kind, is asked, never guessed."""
    if (robbed := robbed_on_the_way_out(steps)) is not None:
        return "clarify", (run, [], robbed)  # D-381: a walk out that robs a townsman is asked, not walked
    walks = [s for s in steps if s["verb"] in {"go", "enter", "approach"} and s["target"] is None
             and not (s["other"] or s["negated"] or s.get("condition"))]
    for step in walks:
        _bind_door_step(run, step, text, cands)  # at one's door: that one, no question
        asked = _which_of_the_kind(run, _walk_kind(step), text)
        if asked is not None:
            return "clarify", (run, *asked)
    return None


def only_looks_around(step: dict[str, Any]) -> bool:
    """Return whether the step looks at nothing in particular."""
    from grounded_action import _LOOK_AROUND
    return (step["verb"] == "inspect" and step["target"] is None
            and not (step["detail"] or step["part"] or step["place_noun"])
            and bool(_LOOK_AROUND.search(" ".join(step["tokens"])) or len(step["tokens"]) <= 2))


def _another_place_meant(session, player_input: str, target: dict[str, Any], steps: list[dict[str, Any]]):
    """Return the decision when the words do not point at the one place the reading picked, else None."""
    from grounded_action import _a_better_named_place
    asked = _bare_kind_question(session, player_input, target, steps)
    if asked is None and target["kind"] == "place" and _a_better_named_place(session, player_input, target):
        return "defer", None  # "Kanyon Öyküsü Ciltevi'ne": a word shared with the inn is not the library's name
    return asked


def _bare_kind_question(session, player_input: str, target: dict[str, Any], steps: list[dict[str, Any]]):
    """D-610, D-299: the reading picked one place of a kind the line names only by its word, and the town has more."""
    from grounded_action import _kind_said, _Run, candidates, fold
    if target["kind"] != "place" or any(s.get("other") for s in steps):
        return None
    if not _kind_said(session.world_state, target["record"], fold(player_input).split()):
        return None
    run = _Run(session, player_input)
    kind = target["record"].get("place_kind") or target["record"].get("scene_kind")
    asked = _which_of_the_kind(run, kind, player_input)
    if asked is None:
        _rebind_to_door(run, player_input, target, candidates)  # at one's door: that one
        return None
    run.model_calls = 1  # the front reading was spent on this line
    return "clarify", (run, *asked)


def _decide_listed_walk(session, player_input: str, place_id: str, inside: bool, *, whole_line: bool = False):
    """The front step chose a listed place; the walk itself is the one a named place gets."""
    from grounded_action import (
        _DOOR_NOUNS, _RELATIONAL, _SAID_AT_THE_END, _Run, _decide_way_out, _line_names_place,
        _walk_to_offer, candidates, fold, plan, spoken_request)
    import front_proposal
    defer = ("defer", None)
    if place_id == front_proposal.WAY_OUT:
        return _decide_way_out(session, player_input)
    offered = _walk_to_offer(session, player_input)
    if offered is not None:
        offered[1][0].model_calls = 1  # the front reading was spent on this line
        return offered
    p = plan(session, player_input)
    steps = [s for s in p["steps"] if not s.get("reported") and not s.get("not_now")]
    if not whole_line and (p["speech"] or any(s.get("question") for s in p["steps"]) or (p["steps"] and not steps)
                           or _SAID_AT_THE_END.search(fold(player_input))):
        return defer  # "hana nasıl giderim?": whatever the model read, Python's own reading says this is no walk
    import timed_gameplay
    if (steps and all(s.get("negated") or s.get("condition") for s in steps)) or timed_gameplay.says_no(player_input):
        return defer  # "hana gitmiyorum": the words themselves say this is no walk
    if not whole_line and (len(steps) > 1 or spoken_request(player_input)):
        return defer  # "hana gidip bira istiyorum": the chain that keeps the rest of the line takes it
    if place_id.startswith(front_proposal.KIND_PREFIX):
        # D-331: a kind the town has not shown yet; the old chain's search-by-kind walks to one that exists or makes one.
        known = next((row for row in searchable_kinds(session) if row["id"] == place_id), None)
        if known is None:
            return defer
        step = _kind_walk_step(known["name"].split(" (")[0], place_id[len(front_proposal.KIND_PREFIX):])
        run = _Run(session, player_input)
        run.model_calls = 1  # the front reading chose this walk
        return "execute", (run, [step], {"steps": [step]})
    target = next((c for c in candidates(session) if c["id"] == place_id and c["kind"] in {"place", "reference", "outside"}),
                  None)
    if target is None or (target["record"].get("inner_of") and any(s.get("outside") or (s.get("target") or {}).get("kind") == "outside" for s in steps)):
        return defer  # 'sokağa çıkıyorum' at a house: a small model can take the first room on the list for it
    here = (session.world_state.get("locations") or {}).get(session.world_state.get("location")) or {}
    if (target["kind"] in {"place", "reference"} and here.get("exit_location_id") != target["id"]
            and not _line_names_place(session.world_state, player_input, target["record"])):
        if steps and all(s["verb"] in {"go", "enter", "approach"} and s["target"] is None and not s["place_noun"]
                         and not s.get("detail") for s in steps):
            # D-331: the old chain cannot bind this walk to any place either ("Bakkala gidiyorum"): ask, no scene.
            question = known_places_question(session, player_input)
            if question:
                run = _Run(session, player_input)
                run.model_calls = 1  # the front reading was spent on this line
                return "clarify", (run, [target], question)
        return defer  # the reading picked a listed place the line never names ("hana giriyorum" went to a workshop)
    decided = _another_place_meant(session, player_input, target, steps)
    if decided is not None:
        return decided
    verb = "enter" if inside and target["kind"] != "outside" else "go"
    tokens = fold(player_input).split()
    if (verb == "go" and not steps and target["kind"] != "outside"
            and any(t.startswith(_DOOR_NOUNS) or t in _RELATIONAL for t in tokens)):
        # "hanın kapısının dışında duruyorum", "önüne geliyorum": no walk in the words, the reading did not say in, and
        # the words put the player at its door or in front of it, so the player comes up to it and stays outside.
        verb = "approach"
    step = {"verb": verb, "target": target, "negated": False}
    run = _Run(session, player_input)
    run.model_calls = 1  # the front reading chose this walk
    return "execute", (run, [step], {"steps": [step]})


def short_name_scores(world: dict[str, Any], cands: list[dict[str, Any]],
                      text: str) -> dict[str, int]:
    """Score 90 each place the clause names by two words of its name (P-K13-1)."""
    return {cand["id"]: 90 for cand in cands
            if cand["kind"] in {"place", "reference"} and any(
                local_places.short_named(world, name, text)
                for name in cand["names"] if name != cand.get("resident"))}


def _walks_out_of_town(step: dict[str, Any]) -> bool:
    words = step["tokens"]
    return step["verb"] == "go" and any(a.startswith(("sehr", "sehir", "kasaba")) and b.startswith("disi")
                                        for a, b in zip(words, words[1:], strict=False))


def robbed_on_the_way_out(steps: list[dict[str, Any]]) -> str | None:
    """The question when one line walks out of town and robs a townsman's place: is he in town? (D-381, S33 b)."""
    import tr_case
    robbed = next((s["target"] for s in steps if s["verb"] == "rob" and (s["target"] or {}).get("kind") == "place"), None)
    if robbed is None or not any(_walks_out_of_town(s) for s in steps):
        return None
    return (f"{tr_case.upper_first(robbed.get('resident') or robbed['label'])} kasabada mı? Şehrin dışına gidiyorum "
            "diyorsun; onu mu arıyorsun, yoksa şehirden mi çıkıyorsun?")
