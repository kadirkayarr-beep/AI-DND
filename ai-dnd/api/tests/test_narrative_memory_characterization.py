"""Characterization of update_narrative_memory and build_narrative_context before they were split into helpers.

One chain of turns hits every branch of the update (NPC memory, location, promises, quests, event references,
discoveries, threads, clarification, resolved threads); the context builder is run over the chain's memory with
several questions. Outputs are compared with narrative_memory_characterization.golden.json.
Without the golden file the test fails and prints what it would hold; never regenerate it to make a failing run pass.
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path
from typing import Any, cast

from api.narrative_memory import (
    MAX_THREADS,
    build_narrative_context,
    empty_narrative_memory,
    update_narrative_memory,
)

GOLDEN = Path(__file__).with_name("narrative_memory_characterization.golden.json")


def world(location="tavern", turn=0, npcs=None):
    return {
        "location": location,
        "flags": {"turn_index": turn},
        "npcs": npcs if npcs is not None else [
            {"id": "npc_kasim", "name": "Kasim", "role": "bartender", "location": "tavern"},
            {"id": "npc_mira", "name": "Mira", "role": "smith", "location": "forest"},
        ],
        "locations": {
            "tavern": {"name": "The Tavern"},
            "forest": {"name": "The Forest"},
            "mill_a": {"name": "Old Mill"},
            "mill_b": {"name": "Old Mill"},
            "unnamed": {},
        },
    }


TURNS = [
    ("Merhaba", "Kasim nods.", {"npc_id": "npc_kasim"}, "tavern"),
    ("Kasim'e söz veriyorum, sonra döneceğim.", "He smiles.", {"npc_id": "npc_kasim"}, "tavern"),
    ("Kasim'e söz veriyorum, sonra döneceğim.", "He smiles again.", {"npc_id": "npc_kasim"}, "tavern"),
    ("What is the news of the mill?", "Rumours.", {"status": "clarification", "target_id": "npc_kasim"}, "tavern"),
    ("I will ask Mira about the forge later", "She is busy.", {
        "target_id": "npc_mira",
        "canonical_quests": [{"quest_id": "q1", "title": "Forge"}, {"quest_id": 3, "title": "bad"}, "x"],
        "event_references": [
            {"summary": "A bell rang", "source": "engine"},
            {"text": "Mira waved", "source": "engine", "npc_id": "npc_mira", "location_id": "forest", "authority": "canonical"},
            {"summary": "ghost", "source": "engine", "npc_id": "npc_nobody"},
            {"summary": "nowhere", "source": "engine", "location_id": "atlantis"},
            {"summary": "", "source": "engine"},
            {"summary": "no source"},
            "junk",
        ],
        "canonical_events": [
            {"authority": "canonical", "event_type": "discovery", "summary": "A hidden door"},
            {"authority": "canonical", "event_type": "major_discovery", "summary": "A vault"},
            {"authority": "narrative", "event_type": "discovery", "summary": "ignored"},
        ],
    }, "forest"),
    ("Tekrar araştır the mill", "Dust.", {"events": [{"summary": "Old mill creaks", "source": "engine"}]}, "mill_a"),
    ("Walk on", "Another mill.", {}, "mill_b"),
    ("Goodbye", "Bye.", {"resolved_thread_ids": ["__fill__"]}, "unnamed"),
]


def run_chain():
    memory: Any = None
    states = []
    for index, (message, narration, action, location) in enumerate(TURNS, start=1):
        action = json.loads(json.dumps(action))
        if action.get("resolved_thread_ids") == ["__fill__"]:
            action["resolved_thread_ids"] = [t["thread_id"] for t in memory["unresolved_threads"][:1]]
        memory = update_narrative_memory(
            memory,
            player_message=message,
            narration=narration,
            action_result=action,
            world_state_before=world(turn=index - 1),
            world_state_after=world(location=location, turn=index),
            world_metadata={"location_name": "Meta Name"},
        )
        states.append(memory)
    for index in range(MAX_THREADS + 3):  # push the thread and history collections past their bounds
        memory = update_narrative_memory(
            memory,
            player_message=f"I promise to bring thing number {index} later",
            narration="ok",
            action_result={},
            world_state_before=world(),
            world_state_after=world(turn=20 + index),
        )
    states.append(memory)
    return states


def run_errors():
    out = []
    bad_calls = [
        dict(player_message="", narration="x", world_state_after={}, world_state_before={}),
        dict(player_message="x", narration="  ", world_state_after={}, world_state_before={}),
        dict(player_message="x", narration="y", world_state_after=[], world_state_before={}),
        dict(player_message="x", narration="y", world_state_after={}, world_state_before=None),
    ]
    for kwargs in bad_calls:
        try:
            update_narrative_memory(None, action_result=None, **kwargs)
            out.append("no error")
        except ValueError as error:
            out.append(str(error))
    try:
        update_narrative_memory({"bogus": 1}, player_message="x", narration="y", action_result=None,
                                world_state_before={}, world_state_after={})
        out.append("no error")
    except ValueError as error:
        out.append(str(error))
    return out


def run_contexts(memory):
    canonical = {"location_id": "forest", "location": {"id": "forest"}}
    cases = {
        "plain": ("hello there", {}, {}, None),
        "id_and_name": ("Ask npc_kasim and Mira about the forge", {"action": "talk"}, canonical, None),
        "ambiguous_name": ("Visit the Old Mill", {}, {"location": {"id": "tavern"}}, None),
        "target_filter": ("Kasim'e söz", {"npc_id": "npc_kasim", "action": "attack"}, {"current_npc_target": {"id": "npc_mira"}}, None),
        "thread_terms": ("I will ask Mira about the forge later", {"action": "travel"}, canonical, {"events": ["e1"]}),
        "direct_query": ("status?", {"action": "status", "location_id": "tavern"}, canonical, {}),
        "skill_check": ("sneak", {"action": "skill_check"}, canonical, {"x": 1}),
    }
    out = {}
    for name, (message, action, canon, ledger) in cases.items():
        packet, diagnostics = build_narrative_context(memory, canon, message, action, ledger)
        out[name] = {"packet": packet, "diagnostics": diagnostics}
    try:
        build_narrative_context(memory, cast(Any, []), "x")
        out["bad_inputs"] = "no error"
    except ValueError as error:
        out["bad_inputs"] = str(error)
    return out


class NarrativeMemoryCharacterizationTests(unittest.TestCase):
    def test_chain_and_contexts_match_golden(self):
        states = run_chain()
        result = {
            "empty": empty_narrative_memory(),
            "states": states,
            "errors": run_errors(),
            "contexts": run_contexts(states[-2]),
            "contexts_last": run_contexts(states[-1]),
        }
        text = json.dumps(result, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
        if not GOLDEN.exists():
            self.fail("NO GOLDEN FILE; its content would be: " + text)
        self.assertEqual(json.loads(text), json.loads(GOLDEN.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
