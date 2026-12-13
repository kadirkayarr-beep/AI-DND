"""Task 5: every roll the engine makes reaches the response (flee, stand-down, forage, adventure checks, attack and
damage dice, saves). The values are copied from the roll the engine already made: no second roll, nothing saved."""
from __future__ import annotations

import copy
import unittest
from unittest.mock import patch

import equipment_economy
import weapon_attack as attack
from api.serializers import SkillCheckResultSerializationError, serialize_combat_result, serialize_skill_check_result
from api.tests.test_three_plays import BARBARIAN, FIGHTER, PlayClient, ROGUE, ThreePlaysTests
from api.tests.test_action_economy import step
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


class FleeFollowUps(FleeAndStandDown):
    async def test_the_blows_after_a_failed_flee_show_their_attack_roll_mode(self):
        await self.fight()
        with d20(1):
            out = await self.say("tamam bu iş sıkıcı, kaçıyorum buradan", PlayClient(narration="Yolun kesiliyor."))
        blows = out["combat_result"]["economy_steps"][0]["enemy_actions"]
        self.assertTrue(blows)
        self.assertEqual(blows[0]["attack_roll_mode"], "normal")
        self.assertEqual(blows[0]["attack_rolls"], [1])

    async def test_a_flight_that_found_the_gap_but_not_the_way_still_shows_its_roll(self):
        await self.fight()
        with d20(15), patch.object(self.session, "commit_location_change", return_value=False):
            out = await self.say("tamam bu iş sıkıcı, kaçıyorum buradan", PlayClient(narration="Yol kapalı."))
        check = out["skill_check_result"]
        self.assertEqual((check["skill"], check["d20"], check["outcome"]), ("Acrobatics", 15, "success"))
        self.assertTrue(self.world["combat"]["active"])


class EconomyStepDice(unittest.TestCase):
    def test_an_attack_step_and_the_blow_after_end_turn_show_their_dice(self):
        s, n = armed()
        with patch("game.roll_d20", return_value=15), patch.object(s.rng, "randint", return_value=3):
            turn = step(s, {"kind": "attack", "target_id": n["id"]}, {"kind": "end_turn"})
        engine = turn["action_result"]
        before = copy.deepcopy(engine)
        shown = serialize_combat_result(engine, s)
        self.assertEqual(engine, before)  # the engine result is only read
        mine = shown["economy_steps"][0]["result"]
        self.assertEqual((mine["attack_roll_mode"], mine["damage_rolls"]), ("normal", [3]))
        self.assertEqual(mine["damage_modifier"], mine["raw_damage"] - 3)
        blow = shown["economy_steps"][1]["enemy_actions"][0]
        self.assertEqual((blow["attack_roll_mode"], blow["damage_rolls"]), ("normal", [3]))

    def test_a_cleave_and_the_blows_after_a_reaction_or_a_declined_one_show_theirs_too(self):
        attack_resolution = {"resolution_type": "attack_roll", "advantage": True, "disadvantage": False}
        swing = {"resolution": attack_resolution, "raw_damage": 7, "damage_rolls": [{"source": "weapon", "rolls": [4]}]}
        steps = [{"kind": "attack", "result": {**swing, "cleave_attack": dict(swing)}},
                 {"kind": "react", "response": dict(swing), "enemy_actions": [dict(swing)]},
                 {"kind": "decline_reaction", "enemy_actions": [dict(swing)]}]
        shown = serialize_combat_result({"action": "action_economy", "economy_steps": steps}, None)["economy_steps"]
        self.assertEqual(shown[0]["result"]["attack_roll_mode"], "advantage")
        self.assertEqual(shown[0]["result"]["cleave_attack"]["damage_rolls"], [4])
        self.assertEqual(shown[0]["result"]["cleave_attack"]["damage_modifier"], 3)
        self.assertEqual(shown[1]["response"]["attack_roll_mode"], "advantage")
        self.assertEqual(shown[1]["enemy_actions"][0]["damage_rolls"], [4])
        self.assertEqual(shown[2]["enemy_actions"][0]["damage_rolls"], [4])

    def test_the_monks_button_strikes_show_their_dice(self):
        import action_economy as economy
        from api.tests.test_roadmap_c15_monk_features import bonus_strike, fight, flurry
        for make in (bonus_strike, flurry):
            with self.subTest(make.__name__):
                s, n = fight(2)
                with patch("game.roll_attack", return_value=15), patch.object(s.rng, "randint", return_value=3):
                    turn = economy.execute(s, {"steps": [make(n)]})
                shown = serialize_combat_result(turn["action_result"], s)["economy_steps"][0]["result"]["attack"]
                self.assertEqual((shown["attack_roll_mode"], shown["damage_rolls"]), ("normal", [3]))
                self.assertEqual(shown["damage_modifier"], shown["raw_damage"] - 3)


class SpellSaveFromOneStep(unittest.TestCase):
    save = {"attack_or_save": "save", "save_roll": 9, "spell_save_dc": 13,
            "resolution": {"resolution_type": "saving_throw", "selected_roll": 9, "total": 12, "dc": 13}}
    hit = {"attack_or_save": "attack", "resolution": {"resolution_type": "attack_roll"}}

    def shown(self, *results):
        """The turn the engine builds: its event fields come from the first magic step (`event_fields`)."""
        first = results[0]
        turn = {"action": "action_economy", "economy_steps": [{"kind": "magic", "result": r} for r in results]}
        if first.get("attack_or_save") == "save":
            turn.update(save_dc=first["spell_save_dc"], save_roll=first.get("save_roll"))
        return serialize_combat_result(turn, None)

    def test_the_total_comes_with_the_roll_and_dc_of_the_same_step(self):
        self.assertEqual(self.shown(self.save)["save_total"], 12)

    def test_a_later_spell_step_never_lends_its_total_to_an_earlier_one(self):
        shown = self.shown(self.hit, self.save)
        self.assertNotIn("save_total", shown)
        self.assertNotIn("save_roll", shown)

    def test_a_total_whose_roll_is_not_the_one_the_turn_shows_is_left_out(self):
        self.assertNotIn("save_total", self.shown({**self.save, "save_roll": 4}))


class RecordedModifiers(unittest.TestCase):
    def roll(self):
        import game
        session = game.create_session(seed=20261350)
        c = session.character
        with d20(14):
            check = session.perform_skill_check("Acrobatics", 12, c["modifiers"], c.get("proficient_skills") or [],
                                                c.get("proficiency_bonus") or 2)
        return session, check

    def test_exhaustion_that_rises_after_the_roll_does_not_abort_the_turn(self):
        session, check = self.roll()
        session.character["exhaustion"] = 2  # the road crossed midnight after the roll
        shown = serialize_skill_check_result({"action": "flee", "check_roll": check}, session)
        self.assertEqual((shown["d20"], shown["total"], shown["total_modifier"]), (14, check["total"], check["total_bonus"]))

    def test_a_plain_check_is_still_judged_against_the_character(self):
        session, check = self.roll()
        session.character["exhaustion"] = 2
        plain = {**check, "action": "skill_check", "outcome": check["resolution"]["outcome"].lower()}
        with self.assertRaises(SkillCheckResultSerializationError):
            serialize_skill_check_result(plain, session)

    def test_an_experience_award_in_the_same_turn_that_raises_the_proficiency_bonus_does_not_abort_it(self):
        import xp
        import game
        session = game.create_session(seed=20261351)
        c = session.character
        c["proficient_skills"] = [*c.get("proficient_skills", []), "Investigation"]
        session._receive_xp_award(xp.apply_xp, c, session.world_state, 6490, "quest:setup-four")
        session._xp_level_up = None
        self.assertEqual((c["level"], c["proficiency_bonus"]), (4, 2))
        with d20(14):
            check = session.perform_skill_check("Investigation", 15, c["modifiers"], c["proficient_skills"], c["proficiency_bonus"])
        session._receive_xp_award(xp.apply_xp, c, session.world_state, 45, "quest:clue")
        self.assertEqual((c["level"], c["proficiency_bonus"]), (5, 3))  # the roll above was made with 2
        shown = serialize_skill_check_result({"action": "adventure_check", "check_roll": check}, session)
        self.assertEqual((shown["d20"], shown["proficiency_modifier"], shown["total"]),
                         (14, 2, 14 + check["total_bonus"]))

    def test_recorded_parts_that_do_not_add_up_are_refused(self):
        session, check = self.roll()
        parts = check["resolution"]["modifier_breakdown"]
        for name, broken in (
                ("ability", {**check, "modifier": check["modifier"] + 1}),
                ("proficiency", {**check, "proficiency_bonus": check["proficiency_bonus"] + 1}),
                ("breakdown", {**check, "resolution": {**check["resolution"],
                                                       "modifier_breakdown": {**parts, "circumstantial_modifier": parts["circumstantial_modifier"] + 1}}}),
                ("no breakdown", {**check, "resolution": {k: v for k, v in check["resolution"].items() if k != "modifier_breakdown"}})):
            with self.subTest(name):
                with self.assertRaises(SkillCheckResultSerializationError):
                    serialize_skill_check_result({"action": "flee", "check_roll": broken}, session)

    def test_a_recorded_roll_that_does_not_add_up_is_refused(self):
        session, check = self.roll()
        for name, broken in (("total", {**check, "total": check["total"] + 1}),
                             ("bonus", {**check, "total_bonus": check["total_bonus"] + 1}),
                             ("d20", {**check, "dice": 21})):
            with self.subTest(name):
                with self.assertRaises(SkillCheckResultSerializationError):
                    serialize_skill_check_result({"action": "flee", "check_roll": broken}, session)


class ForageExpert(ThreePlaysTests):
    async def test_a_survival_expert_can_forage(self):
        survivor = {**ROGUE, "proficient_skills": [*(k for k in ROGUE["proficient_skills"] if k != "Perception"), "Survival"],
                    "species_bonus_skills": ["Survival"], "expertise_skills": ["Stealth", "Survival"]}
        await self.begin(survivor)
        c = self.session.character
        self.world["supplies_policy"] = {"enabled": True}
        self.world.setdefault("ground_items_by_location", {})[self.world["location"]] = ["Rations (1 day)"]
        with d20(10):
            out = await self.say("/travel forage", PlayClient())
        check = out["skill_check_result"]
        self.assertTrue(check["expertise"])
        self.assertEqual(check["proficiency_modifier"], 2 * c["proficiency_bonus"])
        self.assertEqual(check["total"], 10 + check["total_modifier"])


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

    def test_a_real_dungeon_check_reaches_the_serializer(self):
        from adventure import play
        import game
        session = game.create_session(seed=20261343)
        with patch.object(play, "_interpret", return_value={"kind": "open"}), \
                patch.object(play, "_closed_door", return_value={"edge_id": "e1"}), \
                patch.object(play.dungeon, "open_door"), d20(14):
            result = play.resolve_dungeon_turn(session, "kapıyı açıyorum", game._hideout_check)
        shown = serialize_skill_check_result(result["action_result"], session)
        self.assertEqual(shown["d20"], 14)
        self.assertEqual(shown["total"], 14 + shown["total_modifier"])

    def test_a_real_adventure_check_reaches_the_serializer(self):
        import game
        session = game.create_session(seed=20261344)
        with d20(14):
            result = game._adventure_check_reply(session, "Investigation")
        shown = serialize_skill_check_result(result["action_result"], session)
        self.assertEqual((shown["skill"], shown["d20"], shown["dc"]), ("Investigation", 14, game.DIFFICULTY_DC["medium"]))
        self.assertEqual(shown["outcome"], "success" if result["action_result"]["success"] else "failure")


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

    def test_the_reason_damage_was_reduced_or_raised_is_read_from_what_the_engine_recorded(self):
        for field, reason, damage in (("resistances", "resistance", 3), ("immunities", "immunity", 0),
                                      ("vulnerabilities", "vulnerability", 12)):
            with self.subTest(reason):
                s, n = armed()
                n[field] = ["slashing"]
                shown = self.projected(s, resolve(s, n, rolls=(12,)))
                self.assertEqual((shown["damage_rolls"], shown["damage_modifier"]), ([3], 3))
                self.assertEqual((shown["damage_adjustments"], shown["damage"]), ([reason], damage))

    def test_a_flat_reduction_is_a_reason_too_and_untouched_damage_names_none(self):
        s, n = armed()
        plain = self.projected(s, resolve(s, n, rolls=(12,)))
        self.assertNotIn("damage_adjustments", plain)
        swing = {"resolution": {"resolution_type": "attack_roll"}, "raw_damage": 9, "damage": 6,
                 "damage_rolls": [{"source": "weapon", "rolls": [6]}],
                 "damage_instances": [{"flat_reduction": 3, "resistance_applied": False,
                                       "immunity_applied": False, "vulnerability_applied": False}]}
        self.assertEqual(self.projected(s, swing)["damage_adjustments"], ["flat_reduction"])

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
