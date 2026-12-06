"""Task 5: every roll the engine makes reaches the response (flee, stand-down, forage, adventure checks, attack and
damage dice, saves). The values are copied from the roll the engine already made: no second roll, nothing saved."""
from __future__ import annotations

import copy
import unittest
from unittest.mock import patch

import equipment_economy
import weapon_attack as attack
from api.serializers import serialize_combat_result
from api.tests.test_three_plays import BARBARIAN, FIGHTER, PlayClient, ThreePlaysTests
from api.tests.test_weapon_attack import armed, resolve


def d20(value):
    """The engine's one d20 source for a skill check (`game.roll_d20`)."""
    return patch("game.roll_d20", return_value=value)


class FleeAndStandDown(ThreePlaysTests):
    async def fight(self):
        await self.begin(FIGHTER)
        self.world["npcs"].clear()
        self.session.character.update(current_hp=300, max_hp=300)
        self.foe = self.add_person("Dorn", "Liman işçisi", current_hp=500, max_hp=500, armor_class=30)
        await self.say("liman işçisine vuruyorum", PlayClient(intent="attack"))
        self.assertTrue(self.world["combat"]["active"])

    async def test_a_successful_flee_shows_the_roll_and_leaves(self):
        await self.fight()
        place = self.world["location"]
        with d20(15):
            out = await self.say("tamam bu iş sıkıcı, kaçıyorum buradan", PlayClient(narration="Rıhtım boyunca uzaklaşıyorsun."))
        check = out["skill_check_result"]
        self.assertEqual((check["skill"], check["d20"], check["dc"], check["outcome"]), ("Acrobatics", 15, 12, "success"))
        self.assertEqual(check["total"], 15 + check["total_modifier"])
        self.assertFalse(self.world["combat"]["active"])
        self.assertNotEqual(self.world["location"], place)

    async def test_a_failed_flee_shows_the_roll_and_changes_nothing(self):
        await self.fight()
        place = self.world["location"]
        with d20(1):
            out = await self.say("tamam bu iş sıkıcı, kaçıyorum buradan", PlayClient(narration="Yolun kesiliyor."))
        check = out["skill_check_result"]
        self.assertEqual((check["skill"], check["d20"], check["dc"], check["outcome"]), ("Acrobatics", 1, 12, "failure"))
        self.assertTrue(self.world["combat"]["active"])
        self.assertEqual(self.world["location"], place)

    async def test_the_flee_roll_is_on_the_history_row_after_a_reload(self):
        await self.fight()
        with d20(15):
            out = await self.say("tamam bu iş sıkıcı, kaçıyorum buradan", PlayClient())
        detail = await self.http.get(f"/api/game/campaigns/{self.world['campaign_id']}")
        self.assertEqual(detail.status_code, 200, detail.text)
        self.assertEqual(detail.json()["history"][-1].get("skill_check_result"), out["skill_check_result"])


class StandDownRoll(ThreePlaysTests):
    async def in_a_fight(self):
        await self.begin(FIGHTER)
        self.world["npcs"].clear()
        self.session.character.update(current_hp=300, max_hp=300)
        self.npc = self.add_person("Vesulir", "Liman işçisi", current_hp=500, max_hp=500, armor_class=1, inventory=[])
        await self.say("işçiye yumrukla saldırıyorum", PlayClient(intent="attack"))
        self.assertTrue(self.world["combat"]["active"])

    async def test_a_successful_stand_down_shows_the_roll(self):
        await self.in_a_fight()
        with d20(15):
            out = await self.say("dur dur ya ne vuruyom! kılıcı indiriyorum, tamam abi kusura bakma", PlayClient())
        check = out["skill_check_result"]
        self.assertEqual((check["skill"], check["d20"], check["dc"], check["outcome"]), ("Persuasion", 15, 12, "success"))
        self.assertFalse(self.world["combat"]["active"])

    async def test_a_failed_stand_down_shows_the_roll_and_the_fight_goes_on(self):
        await self.in_a_fight()
        with d20(1):
            out = await self.say("saldırmıyorum teslim ol diyorum ona, bırak halatı, kavga bitsin", PlayClient())
        check = out["skill_check_result"]
        self.assertEqual((check["skill"], check["d20"], check["dc"], check["outcome"]), ("Persuasion", 1, 12, "failure"))
        self.assertTrue(self.world["combat"]["active"])


class Forage(ThreePlaysTests):
    async def foraging(self, roll):
        await self.begin(BARBARIAN)
        self.world["supplies_policy"] = {"enabled": True}
        self.world.setdefault("ground_items_by_location", {})[self.world["location"]] = ["Rations (1 day)"]
        before = len(self.world["inventory"])
        with d20(roll):
            out = await self.say("/travel forage", PlayClient())
        return out, before

    async def test_a_forage_that_finds_food_shows_the_roll(self):
        out, before = await self.foraging(20)
        check = out["skill_check_result"]
        self.assertEqual((check["skill"], check["d20"], check["dc"], check["outcome"]), ("Survival", 20, 15, "success"))
        self.assertGreater(len(self.world["inventory"]), before)

    async def test_the_forage_roll_is_on_the_history_row_after_a_reload(self):
        out, _ = await self.foraging(20)
        detail = await self.http.get(f"/api/game/campaigns/{self.world['campaign_id']}")
        self.assertEqual(detail.status_code, 200, detail.text)
        self.assertEqual(detail.json()["history"][-1].get("skill_check_result"), out["skill_check_result"])

    async def test_a_forage_that_fails_shows_the_roll_and_moves_nothing(self):
        out, before = await self.foraging(1)
        check = out["skill_check_result"]
        self.assertEqual((check["skill"], check["d20"], check["dc"], check["outcome"]), ("Survival", 1, 15, "failure"))
        self.assertEqual(len(self.world["inventory"]), before)


class DungeonAndAdventureChecks(unittest.TestCase):
    def test_the_hideout_check_hands_its_whole_roll_to_the_turn_and_still_answers_a_bool(self):
        import game
        session = game.create_session(seed=20261341)
        rolls = []
        with d20(14):
            passed = game._hideout_check("Investigation", 15, rolls)
        self.assertIsInstance(passed, bool)
        self.assertEqual([r["dice"] for r in rolls], [14])

    def test_a_dungeon_turn_carries_the_roll_its_check_made(self):
        from adventure import play
        import game
        session = game.create_session(seed=20261342)
        made = {"skill": "Athletics", "ability": "strength", "dice": 17, "dice_rolls": [17], "advantage": False,
                "disadvantage": False, "modifier": 3, "proficient": True, "expertise": False, "proficiency_bonus": 2,
                "total_bonus": 5, "total": 22, "dc": 15, "result": "BAŞARILI", "resolution": {"outcome": "SUCCESS"}}

        def check(skill, dc, rolls=None):
            if rolls is not None:
                rolls.append(made)
            return True

        with patch.object(play, "_interpret", return_value={"kind": "open"}), \
                patch.object(play, "_closed_door", return_value={"edge_id": "e1"}), \
                patch.object(play.dungeon, "open_door"):
            result = play.resolve_dungeon_turn(session, "kapıyı açıyorum", check)
        self.assertIs(result["action_result"]["check_roll"], made)


class AttackDice(unittest.TestCase):
    def projected(self, session, result):
        return serialize_combat_result({"action": "attack", **result}, session)

    def test_advantage_shows_both_d20s_and_the_mode(self):
        s, n = armed()
        s.world_state["attack_environment"] = {"pairs": {
            f"player|{n['id']}": {"distance_ft": 5, "attacker_sees_target": True, "target_sees_attacker": False}}}
        result = resolve(s, n, rolls=(4, 15))
        shown = self.projected(s, result)
        self.assertEqual(shown["attack_roll_mode"], "advantage")
        self.assertEqual(shown["attack_rolls"], [4, 15])
        self.assertEqual(shown["attack_roll"], 15)

    def test_disadvantage_mode(self):
        s, n = armed()
        s.world_state["attack_environment"] = {"pairs": {
            f"player|{n['id']}": {"distance_ft": 5, "attacker_sees_target": False, "target_sees_attacker": True}}}
        shown = self.projected(s, resolve(s, n, rolls=(4, 15)))
        self.assertEqual(shown["attack_roll_mode"], "disadvantage")
        self.assertEqual(shown["attack_roll"], 4)

    def test_a_plain_attack_is_normal(self):
        s, n = armed()
        shown = self.projected(s, resolve(s, n, rolls=(12,)))
        self.assertEqual(shown["attack_roll_mode"], "normal")
        self.assertEqual(shown["attack_rolls"], [12])

    def test_damage_dice_and_modifier_come_from_the_roll_the_engine_made(self):
        s, n = armed()
        result = resolve(s, n, rolls=(12,))
        shown = self.projected(s, result)
        self.assertEqual(shown["damage_rolls"], [3])  # randint patched to 3: one d8
        self.assertEqual(shown["damage_modifier"], 3)  # Strength modifier, the engine's own flat part
        self.assertEqual(shown["damage"], sum(shown["damage_rolls"]) + shown["damage_modifier"])

    def test_a_critical_doubles_the_dice_and_leaves_the_modifier(self):
        s, n = armed()
        normal = self.projected(s, resolve(s, n, rolls=(12,)))
        s2, n2 = armed()
        crit = self.projected(s2, resolve(s2, n2, rolls=(20,)))
        self.assertTrue(crit["critical"])
        self.assertEqual(len(crit["damage_rolls"]), 2 * len(normal["damage_rolls"]))
        self.assertEqual(crit["damage_modifier"], normal["damage_modifier"])

    def test_a_miss_carries_no_damage_dice(self):
        s, n = armed()
        shown = self.projected(s, resolve(s, n, rolls=(2,)))
        self.assertNotIn("damage_modifier", shown)
        self.assertEqual(shown.get("damage_rolls", []), [])

    def test_a_grapple_shows_the_save_the_engine_rolled(self):
        s, n = armed()
        with patch("game.roll_d20", return_value=7):
            result = attack.resolve(s, "player", n["id"], "unarmed", {"unarmed_option": "grapple"})
        shown = self.projected(s, result)
        pb = s.character["proficiency_bonus"]
        self.assertEqual(shown["save_roll"], 7)
        self.assertEqual(shown["save_dc"], 8 + s.character["strength_mod"] + pb)
        self.assertEqual(shown["save_total"], result["resolution"]["total"])
        self.assertNotIn("attack_roll_mode", shown)

    def test_nothing_new_is_stored(self):
        s, n = armed()
        result = resolve(s, n, rolls=(12,))
        before = repr(s.serialize_game_state())
        self.projected(s, result)
        self.assertEqual(repr(s.serialize_game_state()), before)
        self.assertNotIn("attack_roll_mode", before)


if __name__ == "__main__":
    unittest.main()
