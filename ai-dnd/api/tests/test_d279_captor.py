"""D-279 / D-221: the abductors of a missing person are their own enemy; the one to be saved is not."""

import copy
import unittest
from unittest.mock import patch

import adventure.dungeon as dungeon
import adventure.evidence as evidence
import adventure.play as play
import adventure.projection as projection
import adventure.templates as templates
import game
import scheduled_events
from api.tests.test_adventure_phase8 import adventure_transition
from api.tests.town_seed import fixed_town


class CaptorTests(unittest.TestCase):
    def _quest(self):
        with fixed_town(self, 790):
            session = game.create_session(seed=4)
        self.session = session
        world = session.world_state
        world["location"] = "tavern"
        world["campaign_id"] = "campaign-a"
        world["npcs"].extend([
            {"id": "npc.source", "location": "tavern", "current_hp": 12, "combat_status": "active"},
            {"id": "npc.missing", "location": "tavern", "current_hp": 9, "combat_status": "active"},
        ])
        quest = templates.instantiate(
            "MISSING_PERSON", quest_id="adv.d279", turn=1, opportunity_key="opportunity:d279",
            creation_evidence="event:d279",
            bindings=templates.prepared_bindings(
                source_npc_id="npc.source", target_npc_id="npc.missing", location_ids=["tavern"]),
            rumor="Biri kaybolmuş.",
        )
        world["quests"].append(quest)
        quest.update(adventure_transition(dict(quest), "DISCOVERED", 2))
        quest.update(adventure_transition(dict(quest), "ACTIVE", 3))
        for key in ("hook", "clue", "site", "cell"):
            next(o for o in quest["objectives"] if o["objective_id"] == key).update(graph_state="COMPLETE")
        threat = next(o for o in quest["objectives"] if o["objective_id"] == "threat")
        threat.update(graph_state="ACTIVE", visibility="known")
        dungeon.ensure(world, "campaign-a")["node"] = "captive"
        play._bind_room_encounter(world, "captive")
        return world, quest, threat

    def _active_ids(self):
        world = self.session.world_state
        return [n["id"] for n in scheduled_events.visible_npcs(world) if n.get("location") == world["location"]]

    def _down(self, world, npc_id):
        before = copy.deepcopy(world)
        npc = next(n for n in world["npcs"] if n["id"] == npc_id)
        npc.update(current_hp=0, combat_status="defeated")
        world["flags"]["turn_index"] = world["flags"].get("turn_index", 0) + 1
        evidence.apply_dynamic_evidence(world, before, {})

    def test_captor_placed_in_dungeon(self):
        world, quest, threat = self._quest()
        captor = quest["bindings"]["captor_npc_ids"][0]
        self.assertEqual(threat["target"], captor)
        placed = [n for n in world["npcs"] if n["id"] == captor]
        self.assertEqual(len(placed), 1)
        self.assertEqual(placed[0]["location"], world["location"])  # in the room, attackable
        self.assertIn(captor, world["dungeon_discovery"][dungeon.HIDEOUT_ID]["active_encounter"]["entities"])
        play._bind_room_encounter(world, "captive")
        self.assertEqual(len([n for n in world["npcs"] if n["id"] == captor]), 1)

    def test_defeating_captor_closes_threat_step(self):
        world, quest, threat = self._quest()
        self._down(world, quest["bindings"]["captor_npc_ids"][0])
        self.assertEqual(threat["graph_state"], "COMPLETE")

    def test_defeating_rescuee_does_not_close(self):
        # Regression guard: D-183's rescue exclusion is covered where the missing one is the threat target.
        world, quest, threat = self._quest()
        self._down(world, "npc.missing")
        self.assertEqual(threat["graph_state"], "ACTIVE")

    def test_captor_is_hidden_outside_and_attackable_inside(self):
        world, quest, _ = self._quest()
        captor = quest["bindings"]["captor_npc_ids"][0]
        npc = next(n for n in world["npcs"] if n["id"] == captor)
        self.assertEqual(npc["location"], "tavern")
        self.assertIn(captor, self._active_ids())
        dungeon.hold_captors(world, quest["bindings"], "exit")
        self.assertEqual(npc["location"], f"{dungeon.HIDEOUT_ID}:captive")
        self.assertNotIn(captor, self._active_ids())

    def test_attacking_captor_through_a_turn_closes_threat_step(self):
        world, quest, threat = self._quest()
        captor = quest["bindings"]["captor_npc_ids"][0]
        npc = next(n for n in world["npcs"] if n["id"] == captor)
        with patch("game.roll_d20", return_value=20):
            for _ in range(6):
                if threat["graph_state"] == "COMPLETE":
                    break
                self.session.run_player_turn("Haydut'a saldırıyorum", target_id=captor)
        self.assertLess(npc["current_hp"], 11)
        self.assertEqual(threat["graph_state"], "COMPLETE")

    def test_words_still_close_threat_step(self):
        world, quest, threat = self._quest()
        before = copy.deepcopy(world)
        world["flags"]["turn_index"] += 1
        evidence.apply_dynamic_evidence(world, before, {
            "action": "skill_check", "success": True, "skill": "intimidation", "action_id": "check:sindir"})
        self.assertEqual(threat["graph_state"], "COMPLETE")

    def test_label_is_encounter(self):
        _, quest, _ = self._quest()
        self.assertEqual(projection.affordances(quest), ["Karşılaş"])


if __name__ == "__main__":
    unittest.main()
