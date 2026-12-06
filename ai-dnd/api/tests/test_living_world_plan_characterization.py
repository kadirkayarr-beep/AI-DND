"""Characterization of game.plan_living_world_turn before it was split into helpers.

Each case runs on a fresh seeded session; the golden file holds the returned plan and a digest of the world state
afterwards (living_world_plan_characterization.golden.json). Without the golden file the test fails and prints what
it would hold; never regenerate it to make a failing run pass.
"""
from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path
from typing import Any

import game

GOLDEN = Path(__file__).with_name("living_world_plan_characterization.golden.json")

CASES = [
    # (name, location, input, mode, target_id, combat)
    ("look", "forest", "Etrafıma bakıyorum.", None, None, False),
    ("presence", "forest", "Burada kimler var?", None, None, False),
    ("presence_ask_dm", "forest", "Burada kimler var?", "ask_dm", None, False),
    ("say_mode", "forest", "Etrafıma bakıyorum.", "say", None, False),
    ("ask_dm_look", "forest", "Etrafıma bakıyorum.", "ask_dm", None, False),
    ("tavern_search", "forest", "Yakınlarda bir han arıyorum.", None, None, False),
    ("merchant_search", "forest", "Bir tüccar arıyorum.", None, None, False),
    ("shop_request", "forest", "Satın alacak bir dükkan istiyorum.", None, None, False),
    ("enter_tavern", "forest", "Enter the tavern.", None, None, False),
    ("enter_target", "forest", "Içeri giriyorum.", None, "no_such_place", False),
    ("exit", "forest", "Dışarı çıkıyorum.", None, None, False),
    ("sit", "forest", "Bir yere oturuyorum.", None, None, False),
    ("inspect", "forest", "Etraftaki bir şeyi inceliyorum.", None, None, False),
    ("anchored_inquiry", "forest", "Kapıyı inceliyorum.", None, None, False),
    ("plan_hint", "forest", "Yarın ne yapacağımı planlıyorum.", None, None, False),
    ("talk_target", "forest", "Merhaba, nasılsın?", None, "npc_none", False),
    ("look_combat", "forest", "Etrafıma bakıyorum.", None, None, True),
    ("tavern_search_combat", "forest", "Yakınlarda bir han arıyorum.", None, None, True),
    ("look_town", "tavern", "Etrafıma bakıyorum.", None, None, False),
    ("exit_town", "tavern", "Dışarı çıkıyorum.", None, None, False),
]


def run_case(location, text, mode, target_id, combat):
    session = game.create_session(seed=1729)
    session.world_state["location"] = location
    if combat:
        session.world_state.setdefault("combat", {})["active"] = True
    try:
        plan = session.plan_living_world_turn(text, target_id=target_id, interaction_mode=mode)
        outcome: dict[str, Any] = {"plan": plan}
    except ValueError as error:  # the type and text are part of the behaviour
        outcome = {"error": [type(error).__name__, str(error)]}
    outcome["world_digest"] = {
        key: hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode()).hexdigest()[:16]
        for key, value in sorted(session.world_state.items())
        if key != "scene_state"  # differs between runs of the same code (not stable to pin)
    }
    return outcome


class LivingWorldPlanCharacterizationTests(unittest.TestCase):
    def test_cases_match_golden(self):
        result = {name: run_case(loc, text, mode, target, combat) for name, loc, text, mode, target, combat in CASES}
        text = json.dumps(result, indent=1, sort_keys=True, ensure_ascii=False, default=str) + "\n"
        if not GOLDEN.exists():
            self.fail("NO GOLDEN FILE; its content would be: " + text)
        self.assertEqual(json.loads(text), json.loads(GOLDEN.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
