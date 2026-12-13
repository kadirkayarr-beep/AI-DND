"""Task 5 (addendum A): `spellcasting.slot_maximums` is the full slot count per level, read from the table a long rest
restores to. Projection only: nothing new is saved."""
from __future__ import annotations

import unittest

import character_progression
import spell_scope
from api.serializers import serialize_session_state
from api.tests.test_roadmap_c06 import created_sorcerer, level_two_choices
from api.tests.test_spell_scope import caster
from api.tests.test_death_system import make_session


def shown(session):
    return serialize_session_state(session, None, None)["spellcasting"]


class SlotMaximums(unittest.TestCase):
    def assert_within(self, spellcasting):
        slots, maximums = spellcasting["slots"], spellcasting["slot_maximums"]
        self.assertEqual(set(slots), set(maximums))
        for level in slots:
            self.assertTrue(0 <= slots[level] <= maximums[level], (level, slots, maximums))

    def test_a_level_one_wizard_has_the_table_row(self):
        s, enemy = caster(cls="Wizard")
        self.assertEqual(shown(s)["slot_maximums"], {"1": 2})
        self.assert_within(shown(s))

    def test_a_level_three_cleric_has_the_table_row(self):
        s, _ = caster(cls="Cleric")
        s.character.update(level=3, progression_level=3)
        s.world_state["spellcasting_v1"]["slots"] = {"1": 4, "2": 2}
        self.assertEqual(shown(s)["slot_maximums"], {"1": 4, "2": 2})
        self.assert_within(shown(s))

    def test_casting_spends_a_slot_and_the_maximum_stays(self):
        s, enemy = caster(cls="Sorcerer")
        spell_scope.cast(s, "Magic Missile", enemy["id"])
        spellcasting = shown(s)
        self.assertEqual(spellcasting["slots"]["1"], 1)
        self.assertEqual(spellcasting["slot_maximums"]["1"], 2)
        self.assert_within(spellcasting)

    def test_a_long_rest_brings_the_slots_back_to_the_maximums(self):
        s, enemy = caster(cls="Sorcerer")
        spell_scope.cast(s, "Magic Missile", enemy["id"])
        spell_scope.restore_slots(s)  # the call the long rest makes (species_trait_actions._long_rest)
        spellcasting = shown(s)
        self.assertEqual(spellcasting["slots"], spellcasting["slot_maximums"])

    def test_the_engines_own_long_rest_brings_the_slots_back_to_the_maximums(self):
        s = created_sorcerer()
        s.commit_location_change("tavern")  # a rest needs the first scene's clock
        s.world_state["spellcasting_v1"]["slots"]["1"] = 0
        s.resolve_species_trait_action("long_rest")
        spellcasting = shown(s)
        self.assertEqual(spellcasting["slots"], {"1": 2})
        self.assertEqual(spellcasting["slots"], spellcasting["slot_maximums"])

    def test_the_engines_own_level_up_raises_the_maximums(self):
        s = created_sorcerer()
        self.assertEqual(shown(s)["slot_maximums"], {"1": 2})
        delta = character_progression.apply_level_choices(
            s, character_progression.preview_level_up(s, 2), level_two_choices(s))
        self.assertEqual(delta["status"], "applied")
        spellcasting = shown(s)
        self.assertEqual(spellcasting["slot_maximums"], {"1": 3})
        self.assertEqual(spellcasting["slots"], {"1": 3})
        self.assert_within(spellcasting)

    def test_a_non_caster_has_none(self):
        s = make_session()
        s.world_state.pop("spellcasting_v1", None)
        self.assertIsNone(shown(s))

    def test_the_maximums_are_not_saved(self):
        s, _ = caster(cls="Wizard")
        self.assertNotIn("slot_maximums", repr(s.serialize_game_state()))


if __name__ == "__main__":
    unittest.main()
