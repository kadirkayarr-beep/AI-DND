"""G4.2 batch B (D-599): small engine cleanups keep one behaviour each."""
from __future__ import annotations

import contextlib
import io
import types
import unittest
from typing import Any
from unittest.mock import patch

import effect_lifecycle
import game
from api.tests.town_seed import fixed_town
from api.tests.test_roadmap_k03 import active
from api.tests.test_species_traits import make_session


class NarrationOutageTests(unittest.TestCase):
    def test_a_failed_model_call_is_logged_not_printed(self):
        with fixed_town(self, 20261431):
            s = game.create_session(seed=11)
            out = io.StringIO()
            with (
                patch.object(game, "ollama") as model,
                contextlib.redirect_stdout(out),
                self.assertLogs("game_parts.narration", level="DEBUG") as logs,
            ):
                model.chat.side_effect = ConnectionError("offline")
                ask: Any = game.ask_dungeon_master  # the engine wraps it with a session argument at runtime
                ask([], "Etrafa bakıyorum.", session=s)
        self.assertEqual(out.getvalue(), "")
        self.assertTrue(any("Narration" in line for line in logs.output))


class EffectWithoutClockTests(unittest.TestCase):
    def test_an_active_effect_with_no_clock_is_left_to_the_round_counter(self):
        session = make_session("Aasimar", level=3)
        state = session.character["species_trait_state"]
        state.update(active_celestial_form="heavenly_wings", celestial_revelation_turns_remaining=4)
        self.assertNotIn("effect_clock", state)
        session.advance_campaign_time(600, "explicit_wait")
        self.assertTrue(active(session))
        self.assertEqual(state["celestial_revelation_turns_remaining"], 4)
        self.assertNotIn("effect_clock", state)
        self.assertEqual(effect_lifecycle.advance_effects(session, 60, "evt-x", "clock"), [])


class ThreadFailureTests(unittest.TestCase):
    def test_a_broken_thread_writer_is_logged_and_clears_the_thread_turn(self):
        import town_knowledge
        session = types.SimpleNamespace(_thread_turn={"x": 1})
        with self.assertLogs("town_knowledge", level="ERROR"):
            try:
                raise RuntimeError("boom")
            except RuntimeError:
                town_knowledge.log_thread_failure(session)
        self.assertIsNone(session._thread_turn)


class OneNameForOneStepTests(unittest.TestCase):
    def test_the_skill_picker_and_the_skill_roller_have_two_different_names(self):
        self.assertTrue(callable(game._fx_pick_skill))
        self.assertTrue(callable(game._fx_skill_check))
        self.assertFalse(hasattr(game, "_fx_check_skill"))


if __name__ == "__main__":
    unittest.main()
