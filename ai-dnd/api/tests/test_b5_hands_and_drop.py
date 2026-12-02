"""B5: D-639 drop branch prunes surfaces, D-641 one off-hand label, D-640 two-handed main is marked."""
import unittest
from unittest.mock import patch

import equipment_economy
import equipment_ops


def _world(**extra):
    return {
        "location": "yol",
        "inventory": [
            {"item_id": "item_g1", "name": "Büyük Kılıç (Greatsword)", "weapon_id": "greatsword"},
            {"item_id": "item_s1", "name": "Kalkan"},
            {"item_id": "item_c1", "name": "Kutsal Sembol"},
        ],
        "equipment": {"main_hand": None, "off_hand": None},
        **extra,
    }


class B5Tests(unittest.TestCase):
    def test_d639_drop_prunes_surfaces_once(self):
        world = _world()
        with patch.object(equipment_economy, "_prune_surfaces") as prune:
            equipment_ops.apply(world, "drop", ["item_c1"])
        prune.assert_called_once_with(world)
        self.assertEqual([i["item_id"] for i in world["ground_items_by_location"]["yol"]], ["item_c1"])

    def test_d641_bag_shield_gets_no_label_while_another_item_is_in_the_off_hand(self):
        world = _world()
        world["equipment"]["off_hand"] = "item_c1"
        labels = equipment_economy.public_inventory(world)
        self.assertEqual(labels[1], "Kalkan [item_s1]")
        self.assertEqual(labels[2], "Kutsal Sembol [item_c1] (kuşanılmış) (ikinci el)")
        self.assertEqual(sum("(ikinci el)" in label for label in labels), 1)

    def test_d640_two_handed_main_is_marked(self):
        world = _world()
        world["equipment"]["main_hand"] = "item_g1"
        labels = equipment_economy.public_inventory(world)
        self.assertEqual(labels[0], "Büyük Kılıç (Greatsword) [item_g1] (kuşanılmış) (iki elli) (ana el)")


if __name__ == "__main__":
    unittest.main()
