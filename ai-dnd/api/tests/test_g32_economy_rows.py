"""G3.2 rows: D-253 bundle price is the sum of its parts; D-412 the purse answer names what the purse holds."""
import unittest
from unittest.mock import MagicMock, patch

import equipment_economy
import game


class TestBundlePrice(unittest.TestCase):
    def test_bow_and_arrows_is_priced_by_both_parts(self):
        bow = equipment_economy.price({"name": "Kısa Yay", "weapon_id": "shortbow"})
        both = equipment_economy.price({"name": "Kısa Yay & 20 Ok", "weapon_id": "shortbow"})
        self.assertEqual(both - bow, 100)  # 20 arrows = 1 gp

    def test_a_bundle_part_with_no_price_source_is_refused(self):
        with self.assertRaises(equipment_economy.EquipmentError):
            equipment_economy.price({"name": "Kısa Yay & Kalkan", "weapon_id": "shortbow"})


class TestPurseAnswer(unittest.TestCase):
    def say(self, purse):
        world = {"currency": {"player": purse}, "inventory": [], "npcs": [], "location": "x"}
        with patch.object(game, "_session", return_value=MagicMock(spec=game.GameSession, world_state=world)), \
                patch.object(game, "_current_door", return_value=None):
            return str(game.resolve_python_world_action("barmene 5 altın veriyorum"))

    def test_a_purse_of_500_copper_is_not_called_empty_of_gold(self):
        text = self.say(500)
        self.assertIn("5 altın 0 bakır", text)
        self.assertNotIn("ortada yok", text)

    def test_an_empty_purse_says_so(self):
        self.assertIn("hiç para yok", self.say(0))
