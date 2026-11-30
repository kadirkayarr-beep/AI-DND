"""D-603: PHB 2024 p.377 Unconscious: the creature drops whatever it is holding."""
import unittest

from api.tests import test_death_system as death_fixtures


class UnconsciousDropsHeldItemsTests(unittest.TestCase):
    def session(self, hands):
        s = death_fixtures.make_session()
        s.world_state["equipment"] = dict(hands)
        s.world_state["inventory"] = [
            {"item_id": "sword-1", "name": "Longsword", "weapon_id": "longsword"},
            {"item_id": "dagger-1", "name": "Dagger", "weapon_id": "dagger"},
            {"item_id": "shield-1", "name": "Shield"},
        ]
        return s

    def test_falling_to_zero_hp_empties_both_hands_and_keeps_the_items(self):
        s = self.session({"main_hand": "sword-1", "off_hand": "dagger-1"})
        s._apply_player_damage(20, took_damage=True)
        self.assertEqual(s.world_state["player_combat_status"], "unconscious")
        self.assertEqual(s.world_state["equipment"], {"main_hand": None, "off_hand": None})
        self.assertEqual([i["item_id"] for i in s.world_state["inventory"]], ["sword-1", "dagger-1", "shield-1"])

    def test_damage_that_leaves_hit_points_keeps_the_hands(self):
        s = self.session({"main_hand": "sword-1", "off_hand": "dagger-1"})
        s._apply_player_damage(5, took_damage=True)
        self.assertEqual(s.world_state["equipment"], {"main_hand": "sword-1", "off_hand": "dagger-1"})

    def test_a_strapped_shield_stays_on_the_arm(self):
        s = self.session({"main_hand": "sword-1", "off_hand": "shield-1"})
        s._apply_player_damage(20, took_damage=True)
        self.assertEqual(s.world_state["equipment"], {"main_hand": None, "off_hand": "shield-1"})


if __name__ == "__main__":
    unittest.main()
