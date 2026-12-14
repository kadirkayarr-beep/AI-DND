"""The owner's 2024 dice guide (docs/design/ZAR_KURALLARI_DND2024_20261114.md) pinned against the engine, row by row.

Each test carries the guide's id in its name. A row is here only when the engine implements it and no other test covered it;
rows the engine does not implement are debt rows (docs/agents/debt-register.md), not tests. Every number below is the guide's:
the test names the number, not the engine's habit.
"""
from __future__ import annotations

import copy
import unittest
from unittest.mock import patch

import game
import local_adventure_catalog as catalog
import weapon_attack as attack
from api.serializers import serialize_session_state
from api.tests import test_exploration_package as baseline
from api.tests.test_bounded_encounter import NativeBase
from api.tests import test_d200_leaving_reach_opportunity_attack as d200
from api.tests.test_death_system import make_session, start_test_combat
from api.tests.test_initiative import actors, battle
from api.tests.test_spell_scope import caster
from api.tests.test_weapon_attack import armed, resolve
import spell_scope


def dying(exhaustion=0):
    """A character at 0 HP on its turn in a fight: the next death save is the first."""
    session = make_session()
    start_test_combat(session)
    session.character["current_hp"] = 0
    session.world_state["player_combat_status"] = "unconscious"
    session.character["exhaustion"] = exhaustion
    return session


def death_save(session, d20):
    with patch("game.roll_d20", return_value=d20):
        return game._resolve_player_death_turn(session=session)


class DeathSaveTests(unittest.TestCase):
    """Guide 6.0, 6.2 and rows X00-X02: a death save is a D20 Test; exhaustion lowers it by 2 per level; no ability modifier."""

    def test_X00_exhaustion_one_d20_eleven_totals_nine_and_fails(self):
        result = death_save(dying(exhaustion=1), 11)
        self.assertEqual((result["roll"], result["modifier"], result["total"]), (11, -2, 9))
        self.assertEqual((result["outcome"], result["successes"], result["failures"]), ("failure", 0, 1))

    def test_X00_exhaustion_one_d20_twelve_totals_ten_and_succeeds(self):
        result = death_save(dying(exhaustion=1), 12)
        self.assertEqual((result["roll"], result["modifier"], result["total"]), (12, -2, 10))
        self.assertEqual((result["outcome"], result["successes"], result["failures"]), ("success", 1, 0))

    def test_X00_each_level_costs_two_so_exhaustion_three_needs_a_sixteen(self):
        self.assertEqual(death_save(dying(exhaustion=3), 15)["outcome"], "failure")
        self.assertEqual(death_save(dying(exhaustion=3), 16)["outcome"], "success")

    def test_X00_no_exhaustion_keeps_the_plain_ten_and_adds_no_ability_modifier(self):
        session = dying()
        session.character.update(constitution=20, constitution_mod=5, dexterity_mod=5)
        session.character["modifiers"] = {"constitution": 5, "dexterity": 5}
        result = death_save(session, 9)
        self.assertEqual((result["modifier"], result["total"], result["outcome"]), (0, 9, "failure"))
        self.assertEqual(death_save(dying(), 10)["outcome"], "success")

    def test_X01_natural_one_is_two_failures_whatever_the_penalty(self):
        for exhaustion in (0, 1, 5):
            with self.subTest(exhaustion=exhaustion):
                result = death_save(dying(exhaustion), 1)
                self.assertEqual((result["outcome"], result["failures"]), ("natural_1", 2))

    def test_X02_natural_twenty_gives_one_hp_whatever_the_penalty_and_resets_the_counters(self):
        for exhaustion in (0, 1, 5):
            with self.subTest(exhaustion=exhaustion):
                session = dying(exhaustion)
                death = session.world_state["death_state"]
                death["successes"], death["failures"] = 2, 2
                result = death_save(session, 20)
                self.assertEqual(result["outcome"], "revived")
                self.assertEqual(session.character["current_hp"], 1)
                self.assertEqual((result["successes"], result["failures"]), (0, 0))

    def test_X00_a_negative_total_prints_the_same_minus_as_the_modifier(self):
        session = dying(exhaustion=5)
        result = death_save(session, 2)
        self.assertEqual((result["modifier"], result["total"]), (-10, -8))
        line = game._death_save_line(result, session=session)
        self.assertIn("Tükenmişlik −10, toplam −8.", line)
        self.assertNotIn("toplam -8", line)

    def test_X00_a_result_saved_before_the_two_fields_still_serializes_without_them(self):
        session = dying()
        old = {"roll": 7, "outcome": "failure", "successes": 0, "failures": 1, "stable": False, "dead": False, "prone": True}
        session.world_state["death_state"]["last_death_save_result"] = copy.deepcopy(old)
        shown = serialize_session_state(session)["death_state"]["last_death_save"]
        self.assertEqual({key: shown[key] for key in old}, old)
        self.assertNotIn("modifier", shown)
        self.assertNotIn("total", shown)

    def test_X00_the_new_result_reaches_the_state_the_screen_reads(self):
        session = dying(exhaustion=2)
        death_save(session, 14)
        shown = serialize_session_state(session)["death_state"]["last_death_save"]
        self.assertEqual((shown["roll"], shown["modifier"], shown["total"]), (14, -4, 10))


class FallenPlayerDamageTests(unittest.TestCase):
    def test_X05_damage_at_zero_hp_is_one_failure_and_a_critical_hit_is_two(self):
        for critical, failures in ((False, 1), (True, 2)):
            with self.subTest(critical=critical):
                session = make_session()
                session.character["current_hp"] = 0
                session.world_state["player_combat_status"] = "unconscious"
                game._apply_player_damage(3, critical=critical, took_damage=True, session=session)
                self.assertEqual(session.world_state["death_state"]["failures"], failures)
                self.assertFalse(session.world_state["death_state"]["dead"])

    def test_X05_damage_at_zero_hp_that_reaches_the_maximum_kills_outright(self):
        session = make_session()
        session.character["current_hp"] = 0
        session.world_state["player_combat_status"] = "unconscious"
        result = game._apply_player_damage(session.character["max_hp"], critical=False, took_damage=True, session=session)
        self.assertEqual(result["status"], "dead")


class RollRuleTests(unittest.TestCase):
    def test_D06_three_advantage_sources_and_one_disadvantage_source_roll_one_die(self):
        s, ns = actors(player={"initiative_rules": {"advantage_sources": ["a", "b", "c"], "disadvantage_sources": ["d"]}})
        with patch("game.roll_d20", side_effect=[9, 1]) as roller:
            s.start_combat(ns[0])
        self.assertEqual(roller.call_count, 2, "one d20 for the player, one for the enemy; not two for the player")
        result = s.world_state["combat"]["initiative_results"]["player"]
        self.assertEqual(result["raw_rolls"], [9])
        self.assertTrue(result["advantage_cancelled"])

    def test_D06_one_advantage_source_alone_still_rolls_two_and_keeps_the_higher(self):
        s, _ = battle(player={"initiative_rules": {"advantage_sources": ["a", "b", "c"]}}, rolls=[3, 17, 1])
        result = s.world_state["combat"]["initiative_results"]["player"]
        self.assertEqual((result["raw_rolls"], result["selected_roll"]), ([3, 17], 17), "many sources give two dice, not four")

    def test_C13_exhaustion_two_lowers_an_ability_check_by_four(self):
        totals = {}
        for exhaustion in (0, 2):
            session = game.create_session(seed=20261601)
            c = session.character
            c["exhaustion"] = exhaustion
            with patch("game.roll_d20", return_value=14):
                check = session.perform_skill_check("Acrobatics", 12, c["modifiers"], c.get("proficient_skills") or [],
                                                    c.get("proficiency_bonus") or 2)
            totals[exhaustion] = check["total"]
        self.assertEqual(totals[0] - totals[2], 4)

    def test_C13_exhaustion_does_not_touch_a_damage_roll(self):
        damage = {}
        for exhaustion in (0, 2):
            s, enemy = caster(cls="Wizard")
            s.character["cantrips"] = ["Fire Bolt"]
            s.world_state["spellcasting_v1"]["cantrips"] = ["Fire Bolt"]
            s.character["exhaustion"] = exhaustion
            enemy["armor_class"] = 10
            with patch("game.roll_d20", return_value=18), patch.object(s.rng, "randint", return_value=4):
                result = spell_scope.cast(s, "Fire Bolt", enemy["id"])
            self.assertEqual(result["resolution"]["outcome"], "HIT")
            damage[exhaustion] = result["damage"]
        self.assertEqual(damage[0], damage[2])
        self.assertEqual(damage[2], 4)


class ConditionRuleTests(unittest.TestCase):
    def test_C10_a_poisoned_target_saving_against_wisdom_has_no_disadvantage(self):
        session, enemy = armed()
        enemy["conditions"] = ["poisoned"]
        with patch.object(session, "roll_d20", side_effect=[18, 4]):
            result = attack.save(session, enemy["id"], ["wisdom"], 10, "wisdom")
        self.assertEqual((result["raw_rolls"], result["disadvantage"], result["outcome"]), ([18], False, "SUCCESS"))

    def test_C11_a_stunned_target_hit_from_five_feet_is_not_a_critical_hit(self):
        session, enemy = armed()
        enemy["conditions"] = ["stunned"]
        result = resolve(session, enemy, rolls=(10, 10))
        self.assertIn("target_stunned", result["advantage_sources"])
        self.assertTrue(result["hit"])
        self.assertFalse(result["critical"])

    def test_C12_a_paralyzed_target_hit_from_five_feet_is_a_critical_hit_but_a_miss_stays_a_miss(self):
        session, enemy = armed()
        enemy["conditions"] = ["paralyzed"]
        hit = resolve(session, enemy, rolls=(10, 10))
        self.assertTrue(hit["hit"] and hit["critical"])
        session, enemy = armed()
        enemy["conditions"] = ["paralyzed"]
        enemy["armor_class"] = 30
        miss = resolve(session, enemy, rolls=(10, 10))
        self.assertFalse(miss["hit"] or miss["critical"], "automatic critical is not automatic hit")

    def test_C12_a_paralyzed_target_hit_from_afar_is_not_a_critical_hit(self):
        session, enemy = armed("Shortbow", distance=30)
        enemy["conditions"] = ["paralyzed"]
        result = resolve(session, enemy, "Shortbow", rolls=(10, 10))
        self.assertTrue(result["hit"])
        self.assertFalse(result["critical"])


class ExplorationRollTests(NativeBase):
    """A01 and P02 through the real exploration commands (stone ruin); the town is pinned by seeded_manager."""
    canonical = baseline.ExplorationPackageTests.canonical
    arrive = baseline.ExplorationPackageTests.arrive
    enter = baseline.ExplorationPackageTests.enter
    check = baseline.ExplorationPackageTests.check

    def test_A01_an_unlocked_door_opens_without_a_d20(self):
        self.enter()
        self.check("/explore door stone_oak_door unlock")
        with patch("game.roll_d20", side_effect=AssertionError("An unlocked door needs no roll")):
            _, answer = self.call("/explore door stone_oak_door open")
        door = next(d for d in self.session.world_state["doors"] if d["id"] == "stone_oak_door")
        self.assertTrue(door["open"])
        self.assertFalse(door["locked"])
        self.assertFalse(answer.get("skill_check_result"))

    def test_P02_an_active_perception_total_below_the_dc_fails_although_the_passive_score_meets_it(self):
        self.enter()
        player = self.session.character
        player["proficient_skills"] = [s for s in player["proficient_skills"] if s != "Perception"]
        player["expertise_skills"] = []
        player["modifiers"]["wisdom"] = 5  # passive 10 + 5 = 15, the room's search DC
        self.assertEqual(catalog.SEARCH_POLICIES[catalog.ENTRY]["dc"], 15)
        answer = self.check("/explore search", 1)
        result = answer["skill_check_result"]
        self.assertEqual((result["skill"], result["total"]), ("Perception", 6))
        self.assertEqual(result["outcome"], "failure")
        self.assertEqual(self.session.world_state[catalog.KEY]["discoveries"], [])


class TeleportDrawsNoOpportunityAttackTests(unittest.TestCase):
    """C08 (guide 5.6): a teleport spends no movement, so leaving the enemy's reach draws no Opportunity Attack."""

    def test_C08_cloud_jaunt_out_of_reach_costs_no_hit_points_and_no_enemy_reaction(self):
        walk = d200.LeavingTheYolcusReachTests("test_leaving_reach_draws_one_opportunity_attack_with_the_reaction")
        walk.setUp()  # a fight with the Yolcu 5 feet away; its reaction is free and any swing would hit
        session = walk.session
        session.character.update(species="Goliath", race="Goliath", giant_ancestry="cloud", level=5)
        hp = session.character["current_hp"]
        answer = session.resolve_species_trait_action("cloud_jaunt")
        self.assertEqual(answer["effects"]["teleport_distance_ft"], 30)
        self.assertEqual(session.character["current_hp"], hp)
        self.assertFalse(walk.yolcu_budget["reaction_spent"])


if __name__ == "__main__":
    unittest.main()
