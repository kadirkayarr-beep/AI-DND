"""Regression-risk matrix for event chains, interruption, and existing receipts."""

import copy
import json
import tempfile
import unittest
from contextlib import AsyncExitStack, closing
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import httpx
import campaign_time as clock
import game
import scheduled_events as events
import spell_scope
import timed_gameplay
from api.persistence.campaign_models import CampaignStorageError
from api.persistence.campaign_store import CampaignStore
from api.serializers import serialize_session_state
from api.session_manager import SessionManager
from api.tests import test_campaign_time as v1
from api.tests.test_campaign_time import scene, turn


from api.auth import FixedAuthenticator
from api.tests.auth_fixture import TEST_PLAYER
from api.tests.expected_logs import expects_error_logs
def flag(key, value=True):
    return {"kind": "flag", "key": f"scheduled:{key}", "value": value}


def event(session, identity, start=60, end=120, **kwargs):
    return events.register_event(
        session.world_state, event_id=identity, window_start=start,
        window_end=end, location_id="tavern", **kwargs,
    )


class EventEdgeTests(unittest.TestCase):
    def test_active_arrival_and_late_aftermath_never_assume_success(self):
        for inside in (True, False):
            session = scene()
            item = event(session, "arrival", 60, 120, summary="Kervan saldırıya uğradı.",
                         aftermath="Kırılmış arabalar var.", effects=[flag("caravan_survived", False)])
            session.commit_location_change("forest")
            session.advance_campaign_time(90 if inside else 150, "explicit_wait")
            self.assertFalse(item["player_observed"])
            session.commit_location_change("tavern")
            now = session.world_state["campaign_time"]["elapsed_seconds"]
            events.process_events(session.world_state, now, now,
                                  observation={"kind": "arrival", "location_id": "tavern"})
            self.assertEqual(item["status"], "OCCURRED")
            self.assertFalse(session.world_state["flags"]["scheduled:caravan_survived"])
            self.assertEqual(item["player_known_summary"], "Kervan saldırıya uğradı." if inside else "Kırılmış arabalar var.")
            self.assertEqual(item["encounter_status"], "OBSERVED" if inside else "MISSED")
            self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], now)

    def test_long_action_crosses_many_windows_without_retroactive_splitting(self):
        session = scene()
        # Deliberately reversed insertion and lexical order.
        for name, end in (("d", 14400), ("b", 5400), ("c", 10800), ("a", 3600)):
            event(session, name, end - 600, end, summary=f"Private {name}", effects=[flag(name)], behavior="INTERRUPTIVE")
        result = turn(session, "5 saat bekliyorum.")["action_result"]
        self.assertEqual(result["time_result"]["elapsed_seconds"], 18000)
        self.assertEqual(events.public_events(session.world_state), [])
        self.assertEqual({e["canonical_result"]["resolved_at"] for e in session.world_state["scheduled_events"]}, {3600, 5400, 10800, 14400})
        self.assertTrue(all(e["encounter_status"] == "MISSED" for e in session.world_state["scheduled_events"]))

    def test_simultaneous_dependency_priority_causal_location_and_stable_order(self):
        definitions = [
            ("z-parent", [], 0, "", True),
            ("a-child", ["z-parent"], 100, "", False),
            ("y-priority", [], 50, "", True),
            ("x-causal", [], 0, "a", True),
            ("w-stable", [], 0, "b", False),
        ]
        orders = []
        for entries in (definitions, list(reversed(definitions))):
            session = scene()
            for name, deps, priority, group, value in entries:
                event(session, name, dependencies=deps, priority=priority, causal_group=group,
                      effects=[flag("order", value)])
            actual = []
            original = events._occur
            def record(item, world, at):
                actual.append(item["event_id"])
                original(item, world, at)
            with patch.object(events, "_occur", side_effect=record):
                session.advance_campaign_time(600, "explicit_wait")
            orders.append(actual)
            self.assertFalse(session.world_state["flags"]["scheduled:order"])
        self.assertEqual(orders[0], orders[1])
        self.assertEqual(orders[0], ["y-priority", "z-parent", "a-child", "x-causal", "w-stable"])

    def test_chains_recheck_prerequisites_and_followups_once(self):
        session = scene()
        child = event(session, "merchant", 100, 300, dependencies=["ambush"],
                      prerequisites={"scheduled:destroyed": True}, effects=[flag("merchant_missing")])
        parent = event(session, "ambush", 50, 100, effects=[flag("destroyed")], followups=[{
            "event_id": "meeting", "window_start": 350, "window_end": 400,
            "location_id": "tavern", "dependencies": ["merchant"],
            "prerequisites": {"scheduled:merchant_missing": True}, "effects": [flag("meeting_changed")],
        }])
        session.advance_campaign_time(1000, "explicit_wait")
        self.assertEqual(parent["status"], child["status"])
        self.assertTrue(session.world_state["flags"]["scheduled:meeting_changed"])
        canon = copy.deepcopy(session.world_state["scheduled_events"])
        events.process_events(session.world_state, 1000, 1000)
        self.assertEqual(session.world_state["scheduled_events"], canon)
        self.assertEqual(len(canon), 3)

    def test_cycles_and_missing_dependencies_diagnose_without_mutating_canon(self):
        session = scene()
        a = event(session, "cycle-a", dependencies=["cycle-b"], effects=[flag("a")])
        b = event(session, "cycle-b", dependencies=["cycle-a"], effects=[flag("b")])
        missing = event(session, "missing", dependencies=["not-defined"], effects=[flag("missing")])
        independent = event(session, "independent", effects=[flag("independent")])
        session.advance_campaign_time(1000, "explicit_wait")
        self.assertTrue(all(e["status"] == "PENDING" for e in (a, b, missing)))
        self.assertEqual(independent["status"], "OCCURRED")
        self.assertEqual(session.world_state["scheduled_event_diagnostics"][0]["code"], "dependency_cycle_or_missing")
        self.assertNotIn("scheduled:a", session.world_state["flags"])
        self.assertNotIn("dependency_cycle_or_missing", json.dumps(serialize_session_state(session)))
        with self.assertRaises(ValueError):
            event(session, "recursive", followups=[{"followups": []}])

    def test_interruptible_task_keeps_actual_progress_and_remaining_budget(self):
        session = scene()
        session.world_state["locations"]["tavern"]["search_duration_seconds"] = 3600
        item = event(session, "conversation", 1440, 1500, behavior="INTERRUPTIVE", requires_decision=True,
                     summary="Bir yolcu konuşmak istiyor.", effects=[flag("met")])
        result = turn(session, "60 dakika araştırıyorum.")["action_result"]
        self.assertEqual(result["status"], "interrupted")
        self.assertEqual(result["time_result"]["elapsed_seconds"], 1440)
        self.assertEqual(result["time_result"]["remaining_seconds"], 2160)
        self.assertEqual(session.world_state["active_task"]["spent_seconds"], 1440)
        self.assertEqual(item["decision_status"], "PENDING")
        # Window close cannot erase an already-established encounter.
        session.advance_campaign_time(60, "combat_round")
        self.assertEqual(item["decision_status"], "PENDING")
        frozen = session.world_state["campaign_time"]["elapsed_seconds"]
        turn(session, "Konuşmayı seçiyorum.")
        self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], frozen)
        continued = turn(session, "Araştırmaya devam ediyorum.")["action_result"]
        self.assertEqual(continued["time_result"]["elapsed_seconds"], 2160)
        self.assertIsNone(session.world_state["active_task"])

    def test_noninterruptive_and_remote_decisions_do_not_stop_actions(self):
        for local, behavior in ((True, "NON_INTERRUPTIVE"), (False, "INTERRUPTIVE")):
            session = scene()
            item = event(session, "not-a-stop", behavior=behavior, requires_decision=True, summary="Haber.")
            if not local:
                session.commit_location_change("forest")
            result = session.advance_campaign_time(3600, "explicit_wait")
            self.assertEqual(result["elapsed_seconds"], 3600)
            self.assertEqual(item["decision_status"], "NONE")
            self.assertEqual(item["encounter_status"], "MISSED")

    def test_forced_route_obstacle_preserves_progress_until_player_reroutes(self):
        session = scene()
        session.world_state["locations"]["tavern"]["travel_routes"]["castle"] = [300]
        item = event(session, "bridge", 240, 300, behavior="FORCED", route_destination="forest",
                     summary="Köprü çöktü.", effects=[flag("bridge_collapsed"),
                     {"kind": "route_block", "origin": "tavern", "destination": "forest", "blocked": True}])
        with patch.object(session.rng, "randint", return_value=6) as rng:
            first = timed_gameplay.start_travel(session, "forest")
            self.assertEqual(first["time_result"]["elapsed_seconds"], 240)
            self.assertEqual(session.world_state["journey"]["stage_spent_seconds"], 240)
            self.assertFalse(session.world_state["journey"]["stage_checked"])
            refused = turn(session, "Yolculuğa devam ediyorum.")["action_result"]
            self.assertFalse(refused["success"])
            self.assertEqual(item["decision_status"], "PENDING")
            self.assertEqual(rng.call_count, 0)
            alternative = turn(session, "Kale'ye gidiyorum.")["action_result"]
            self.assertEqual(alternative["new_location"], "castle")
            self.assertEqual(alternative["time_result"]["elapsed_seconds"], 540)
            self.assertEqual(item["player_decision"], "reroute")
            session.commit_location_change("tavern")
            again = timed_gameplay.start_travel(session, "forest")
            self.assertEqual(again["status"], "blocked")
            self.assertFalse(again["success"])

    def test_same_time_independent_events_survive_a_decision_stop(self):
        session = scene()
        decision = event(session, "decision", 60, 120, behavior="INTERRUPTIVE", requires_decision=True, summary="Karar.")
        other = event(session, "other", 1, 60, effects=[flag("other")])
        result = session.advance_campaign_time(3600, "explicit_wait")
        self.assertEqual(result["elapsed_seconds"], 60)
        self.assertEqual(decision["decision_status"], "PENDING")
        self.assertEqual(other["status"], "OCCURRED")
        second = event(session, "second-decision", 60, 180, behavior="INTERRUPTIVE",
                       requires_decision=True, summary="Arabacı konuşmak istiyor.")
        session.advance_campaign_time(1, "explicit_wait")
        turn(session, "Karşılaşma: Arabacı konuşmak istiyor.\nKararım: Konuşmayı seçiyorum.")
        self.assertEqual(second["decision_status"], "RESOLVED")
        self.assertEqual(decision["decision_status"], "PENDING")

    def test_interrupted_return_keeps_retrace_progress_without_extra_dice(self):
        session = scene()
        with patch.object(session.rng, "randint", side_effect=[1, 1, 1]):
            timed_gameplay.start_travel(session, "forest")
        item = event(session, "return-stop", 360, 400, behavior="INTERRUPTIVE",
                     requires_decision=True, route_destination="tavern", summary="Dönüş yolunda bir yolcu var.")
        with patch.object(session.rng, "randint", side_effect=AssertionError("No reroll of traversed segment")):
            returned = turn(session, "Geri dönüyorum.")["action_result"]
            self.assertEqual(returned["time_result"]["elapsed_seconds"], 60)
            self.assertEqual(session.world_state["journey"]["stage_spent_seconds"], 60)
            self.assertEqual(item["decision_status"], "PENDING")
            turn(session, "Devam etmeyi seçiyorum.")
            completed = turn(session, "Yolculuğa devam ediyorum.")["action_result"]
            self.assertEqual(completed["time_result"]["elapsed_seconds"], 240)
            self.assertEqual(session.world_state["journey"]["status"], "ARRIVED")
            self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], 600)

    def test_hostile_fact_uses_existing_combat_then_returns_to_decision(self):
        session = scene()
        session.world_state["locations"]["tavern"]["search_duration_seconds"] = 3600
        npc = session.create_npc_from_ai({"name": "Rakip", "role": "Muhafız", "location": "tavern"})
        item = event(session, "hostile", behavior="INTERRUPTIVE", requires_decision=True,
                     summary="Rakip yolunu kesti.", combat_npc_id=npc["id"],
                     effects=[{"kind": "npc_hostility", "npc_id": npc["id"], "hostile": True}])
        turn(session, "1 saat araştırıyorum.")
        self.assertFalse(session.ensure_combat_state()["active"])
        turn(session, "Savaşmak istemiyorum.")
        self.assertFalse(session.ensure_combat_state()["active"])
        hp = session.character["current_hp"]
        start = turn(session, "Savaşmayı seçiyorum.")["action_result"]
        self.assertTrue(start["combat_started"])
        self.assertEqual(session.character["current_hp"], hp)
        self.assertEqual(item["decision_status"], "IN_COMBAT")
        session.end_combat("test_existing_combat")
        self.assertEqual(item["decision_status"], "PENDING")
        self.assertEqual(session.world_state["active_task"]["spent_seconds"], 60)
        result = turn(session, "1 saat araştırıyorum.")["action_result"]
        self.assertEqual(result["status"], "pending_decision")
        self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], 60)

    def test_long_skip_bulk_order_decision_and_no_travel_rolls(self):
        session = scene()
        ends = (clock.DAY, 2 * clock.DAY, 3 * clock.DAY)
        for index, end in enumerate(reversed(ends)):
            event(session, str(index), end - 600, end, effects=[flag(str(index))])
        with patch.object(session.rng, "randint", side_effect=AssertionError("No travel dice while waiting")):
            result = turn(session, "Bir hafta boyunca burada kalıyorum.")["action_result"]
        self.assertEqual(result["time_result"]["elapsed_seconds"], 7 * clock.DAY)
        self.assertEqual(sorted(e["canonical_result"]["resolved_at"] for e in session.world_state["scheduled_events"]), list(ends))
        other = scene()
        pending = event(other, "local", 2 * clock.DAY, 2 * clock.DAY + 600,
                        behavior="INTERRUPTIVE", requires_decision=True, summary="Karar.")
        turn(other, "Bir hafta burada kalıyorum.")
        self.assertEqual(other.world_state["campaign_time"]["elapsed_seconds"], 2 * clock.DAY)
        self.assertEqual(pending["decision_status"], "PENDING")

    def test_calendar_and_windows_cross_midnight_festival_month_and_year(self):
        cases = [
            ({"year": 1501, "month": "Mirtul", "day": 1}, "Mirtul", 2, 1501),
            ({"year": 1501, "month": "Mirtul", "day": 30}, "Kythorn", 1, 1501),
            ({"year": 1500, "month": "Flamerule", "day": 30}, "Midsummer", 1, 1500),
            ({"year": 1501, "month": "Nightal", "day": 30}, "Hammer", 1, 1502),
        ]
        for date, month, day, year in cases:
            session = scene()
            session.world_state["campaign_time"]["start_date"] = date
            session.world_state["campaign_time"]["start_second"] = 23 * 3600 + 50 * 60
            item = event(session, "crossing", 300, 1500, effects=[flag("crossed")])
            session.advance_campaign_time(1200, "explicit_wait",
                                          observation={"kind": "look", "location_id": "tavern"})
            public = clock.public_time(session.world_state)
            self.assertEqual((public["month"], public["day"], public["year"], public["hour"], public["minute"]), (month, day, year, 0, 10))
            self.assertEqual(item["status"], "OCCURRED")
            session.advance_campaign_time(35 * clock.DAY, "explicit_wait")
            self.assertGreater(clock.public_time(session.world_state)["day_index"], 30)

    def test_travel_rolls_persist_and_repetition_exclusion_is_not_permanent(self):
        session = scene()
        with patch.object(session.rng, "randint", side_effect=[1, 1, 1]) as rng:
            timed_gameplay.start_travel(session, "forest")
            self.assertEqual(rng.call_count, 3)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "travel.json"
            session.save_game(path)
            restored = game.create_session(seed=1)
            restored.load_game(path)
            self.assertEqual(restored.world_state["journey"], session.world_state["journey"])
            with patch.object(restored.rng, "randint", side_effect=AssertionError("No second midpoint roll")):
                timed_gameplay.continue_travel(restored)
            self.assertEqual(restored.world_state["campaign_time"]["elapsed_seconds"], 600)
        for recent in ([], ["traveler"], ["traveler", "wagon"]):
            with patch.object(session.rng, "randint", side_effect=[1, 1, 1]):
                encounter, dice = timed_gameplay.travel_dice(session.rng, recent)
            self.assertNotEqual(encounter["pattern"], recent[-1] if recent else None)
            self.assertEqual(len(dice), 3)
        with patch.object(session.rng, "randint", return_value=6) as rng:
            encounter, dice = timed_gameplay.travel_dice(session.rng, [])
        self.assertIsNone(encounter)
        self.assertEqual(rng.call_count, 1)

    def test_hidden_context_journal_npc_projection_and_legitimate_aftermath(self):
        session = scene()
        npc = session.create_npc_from_ai({"name": "Gizli Yolcu", "role": "Yolcu", "location": "tavern"})
        item = event(session, "secret", visibility="hidden", summary="SECRET_DETAIL",
                     aftermath="Kırılmış araba.", aftermath_visible=True,
                     effects=[{"kind": "npc_location", "npc_id": npc["id"], "location_id": "forest"}])
        turn(session, "3 saat bekliyorum.")
        public = serialize_session_state(session)
        context = game.build_world_context(npc, session=session)
        for projection in (public, context):
            self.assertNotIn("SECRET_DETAIL", json.dumps(projection))
            self.assertNotIn(npc["id"], {n["id"] for n in projection["npcs"]})
        self.assertEqual(public["known_scheduled_events"], [])
        with patch.object(game.ollama, "chat", return_value={"message": {"content": "Çevrendeki izlere bakıyorsun."}}):
            turn(session, "Etrafa bakıyorum.")
        self.assertEqual(item["player_known_summary"], "Kırılmış araba.")
        self.assertNotIn("SECRET_DETAIL", json.dumps(serialize_session_state(session)))

    def test_event_processing_no_time_autoforward_and_old_v1_fields_load(self):
        session = scene()
        item = event(session, "future", 3600, 5400, effects=[flag("future")])
        before = copy.deepcopy(session.world_state["campaign_time"])
        for key in events.EXTENSIONS:
            item.pop(key, None)  # Current V1 shape remains valid without a migration.
        events.process_events(session.world_state, 0, 0)
        self.assertEqual(session.world_state["campaign_time"], before)
        self.assertEqual(item["status"], "PENDING")
        events.process_events(session.world_state, 0, 5400)
        self.assertEqual(session.world_state["campaign_time"], before)
        self.assertEqual(item["status"], "OCCURRED")
        events.validate_events(session.world_state["scheduled_events"], session.world_state)

    def test_interrupted_rest_does_not_grant_unearned_healing_or_resources(self):
        session = scene()
        session.character["current_hp"] -= 3
        hp = session.character["current_hp"]
        event(session, "rest-stop", 1200, 1800, behavior="FORCED", summary="Binadan çıkman gerekiyor.")
        result = session.resolve_species_trait_action("long_rest")
        self.assertFalse(result["effects"]["rest_completed"])
        self.assertEqual(session.character["current_hp"], hp)
        self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], 1200)

    def test_normal_death_checkpoint_retains_pending_progress_but_not_rng(self):
        session = scene()
        npc = session.create_npc_from_ai({"name": "Rakip", "role": "Muhafız", "location": "tavern"})
        event(session, "combat", behavior="INTERRUPTIVE", requires_decision=True,
              summary="Rakip.", combat_npc_id=npc["id"])
        turn(session, "1 saat araştırıyorum.")
        checkpoint_time = session.world_state["campaign_time"]["elapsed_seconds"]
        checkpoint_task = copy.deepcopy(session.world_state["active_task"])
        turn(session, "Savaşmayı seçiyorum.")
        session.advance_campaign_time(6, "combat_round")
        session.rng.randint(1, 20)
        rng = session.rng.getstate()
        session._restore_combat_death_checkpoint("test")
        self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], checkpoint_time)
        self.assertEqual(session.world_state["active_task"], checkpoint_task)
        self.assertEqual(events.pending_events(session.world_state)[0]["decision_status"], "PENDING")
        self.assertEqual(session.rng.getstate(), rng)
        self.assertEqual(scene().world_state["campaign_time"]["elapsed_seconds"], 0)


class EventEdgeApiTests(unittest.IsolatedAsyncioTestCase):
    asyncSetUp = v1.ClockApiTests.asyncSetUp
    asyncTearDown = v1.ClockApiTests.asyncTearDown

    async def test_interrupted_orc_short_rest_keeps_depleted_uses_after_reopen_and_replay(self):
        session = self.manager.get(self.sid).game_session
        session.character.update(species="Orc", race="Orc", level=1, proficiency_bonus=2)
        game.initialize_species_trait_state(session=session)
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        traits_before = copy.deepcopy(session.character["species_trait_state"])
        event(session, "orc-rest-stop", 1200, 1800, behavior="INTERRUPTIVE",
              requires_decision=True, summary="A visitor interrupts the short rest.",
              effects=[flag("orc_rest_encounter")])
        campaign_id = self.created["campaign_id"]
        request = {"action": "short_rest", "action_id": str(uuid4())}
        stored_before = self.store.get_campaign(campaign_id)

        def assert_interrupted(character, world):
            self.assertEqual(character["species"], "Orc")
            self.assertEqual(character["species_trait_state"], traits_before)
            self.assertEqual(character["species_trait_state"]["adrenaline_rush_uses_remaining"], 0)
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], 1200)
            pending = events.pending_events(world)
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0]["event_id"], "orc-rest-stop")
            self.assertEqual(pending[0]["status"], "OCCURRED")
            self.assertEqual(pending[0]["decision_status"], "PENDING")
            self.assertEqual(pending[0]["canonical_result"]["effects_applied"], 1)
            self.assertTrue(world["flags"]["scheduled:orc_rest_encounter"])

        first = await self.http.post(
            f"/api/game/sessions/{self.sid}/species-actions", json=request,
        )
        self.assertEqual(first.status_code, 200, first.text)
        response = first.json()
        effects = response["result"]["effects"]
        self.assertFalse(effects["rest_completed"])
        self.assertTrue(effects["time_result"]["interrupted"])
        self.assertEqual(effects["time_result"]["elapsed_seconds"], 1200)
        self.assertNotIn("adrenaline_rush_uses_refreshed", effects)
        assert_interrupted(session.character, session.world_state)
        self.assertEqual(response["state"]["character"]["species_trait_state"], traits_before)
        self.assertEqual(len(response["state"]["pending_event_decisions"]), 1)
        self.assertEqual(response["state"]["pending_event_decisions"][0]["summary"],
                         "A visitor interrupts the short rest.")

        # Inspect the atomic autosave, without an explicit save hiding a missing commit.
        persisted = self.store.get_campaign(campaign_id)
        self.assertEqual(len(persisted.history), len(stored_before.history) + 1)
        engine_save = persisted.payload["engine_save"]
        assert_interrupted(engine_save["player"], engine_save["world_state"])
        receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, request["action_id"]))
        self.assertEqual(receipt["response"], response)

        # Fresh owners must load depleted uses and the committed encounter from disk.
        store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        manager = SessionManager(session_factory=scene, campaign_store=store)
        app = v1.create_app(session_manager=manager,
                            ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test") as http:
            resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            record = manager.get(sid)
            restored = record.game_session
            self.assertIsNot(restored, session)
            assert_interrupted(restored.character, restored.world_state)
            for key in ("campaign_time", "pending_event_decisions", "character"):
                self.assertEqual(resumed.json()["state"][key], response["state"][key])
            before_replay = copy.deepcopy(restored.serialize_game_state())
            rng = restored.rng.getstate()
            journal = copy.deepcopy(record.journal)
            stored = store.get_campaign(campaign_id)
            self.assertEqual(manager.get_turn_action(record, request["action_id"]), receipt)
            with patch.object(restored, "resolve_species_trait_action",
                              side_effect=AssertionError("Replay executed another rest")), \
                 patch.object(manager, "autosave_turn",
                              side_effect=AssertionError("Replay saved another turn")):
                replay = await http.post(
                    f"/api/game/sessions/{sid}/species-actions", json=request,
                )
            self.assertEqual(replay.status_code, 200, replay.text)
            self.assertEqual(replay.json(), {**response, "session_id": sid})
            assert_interrupted(restored.character, restored.world_state)
            self.assertEqual(restored.serialize_game_state(), before_replay)
            self.assertEqual(restored.rng.getstate(), rng)
            self.assertEqual(record.journal, journal)
            self.assertEqual(store.get_campaign(campaign_id), stored)
            self.assertEqual(store.get_turn_action(campaign_id, request["action_id"]), receipt)
            self.assertEqual(manager.get_turn_action(record, request["action_id"]), receipt)

    async def test_interrupted_orc_short_rest_failed_autosave_rolls_back_then_retries_and_replays(self):
        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(species="Orc", race="Orc", level=1, proficiency_bonus=2)
        game.initialize_species_trait_state(session=session)
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        traits_before = copy.deepcopy(session.character["species_trait_state"])
        event(session, "failed-orc-rest-stop", 1200, 1800, behavior="INTERRUPTIVE",
              requires_decision=True, summary="A visitor interrupts the short rest.",
              effects=[flag("failed_orc_rest_encounter")])
        campaign_id = self.created["campaign_id"]
        saved = await self.http.post(f"/api/game/campaigns/{campaign_id}/save")
        self.assertEqual(saved.status_code, 200, saved.text)
        before = copy.deepcopy(session.serialize_game_state())
        clock_before = copy.deepcopy(session.world_state["campaign_time"])
        events_before = copy.deepcopy(session.world_state["scheduled_events"])
        rng_before = session.rng.getstate()
        messages_before = copy.deepcopy(session.messages)
        journal_before = copy.deepcopy(record.journal)
        memory_before = copy.deepcopy(record.narrative_memory)
        receipts_before = copy.deepcopy(record.turn_action_receipts)
        stored_before = self.store.get_campaign(campaign_id)
        self.assertEqual(stored_before.payload["engine_save"], before)
        request = {"action": "short_rest", "action_id": str(uuid4())}
        path = f"/api/game/sessions/{self.sid}/species-actions"

        def assert_interrupted(character, world):
            self.assertEqual(character["species"], "Orc")
            self.assertEqual(character["species_trait_state"], traits_before)
            self.assertEqual(character["species_trait_state"]["adrenaline_rush_uses_remaining"], 0)
            self.assertEqual(world["campaign_time"]["elapsed_seconds"],
                             clock_before["elapsed_seconds"] + 1200)
            pending = events.pending_events(world)
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0]["event_id"], "failed-orc-rest-stop")
            self.assertEqual(pending[0]["status"], "OCCURRED")
            self.assertEqual(pending[0]["decision_status"], "PENDING")
            self.assertEqual(pending[0]["canonical_result"]["effects_applied"], 1)
            self.assertTrue(world["flags"]["scheduled:failed_orc_rest_encounter"])

        def assert_response(response):
            self.assertEqual(response["result"]["action"], "short_rest")
            effects = response["result"]["effects"]
            self.assertFalse(effects["rest_completed"])
            self.assertTrue(effects["time_result"]["interrupted"])
            self.assertEqual(effects["time_result"]["elapsed_seconds"], 1200)
            self.assertNotIn("adrenaline_rush_uses_refreshed", effects)
            self.assertEqual(response["state"]["character"]["species_trait_state"], traits_before)
            self.assertEqual(response["state"]["campaign_time"], clock.public_time(session.world_state))
            pending = response["state"]["pending_event_decisions"]
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0]["summary"], "A visitor interrupts the short rest.")

        def reject_interrupted_rest(*args, **kwargs):
            # Fail only after partial time and the encounter effects have been applied.
            assert_interrupted(session.character, session.world_state)
            receipt = kwargs["turn_action_receipt"]
            self.assertEqual(receipt["action_id"], request["action_id"])
            assert_response(receipt["response"])
            raise CampaignStorageError("test interrupted Orc short rest autosave failure")

        with patch.object(self.store, "save_campaign", side_effect=reject_interrupted_rest) as save:
            failed = await self.http.post(path, json=request)
        self.assertEqual(save.call_count, 1)
        self.assertEqual(failed.status_code, 503, failed.text)
        self.assertEqual(session.serialize_game_state(), before)
        self.assertEqual(session.character["species_trait_state"], traits_before)
        self.assertEqual(session.character["species_trait_state"]["adrenaline_rush_uses_remaining"], 0)
        self.assertEqual(session.world_state["campaign_time"], clock_before)
        self.assertEqual(session.world_state["scheduled_events"], events_before)
        self.assertEqual(events.pending_events(session.world_state), [])
        self.assertNotIn("scheduled:failed_orc_rest_encounter", session.world_state["flags"])
        self.assertEqual(session.rng.getstate(), rng_before)
        self.assertEqual(session.messages, messages_before)
        self.assertEqual(record.journal, journal_before)
        self.assertEqual(record.narrative_memory, memory_before)
        self.assertEqual(record.turn_action_receipts, receipts_before)
        self.assertEqual(self.store.get_campaign(campaign_id), stored_before)
        self.assertIsNone(self.manager.get_turn_action(record, request["action_id"]))
        self.assertIsNone(self.store.get_turn_action(campaign_id, request["action_id"]))
        self.assertNotIn(request["action_id"], record.turn_action_receipts)

        with patch.object(self.store, "save_campaign", wraps=self.store.save_campaign) as save:
            retried = await self.http.post(path, json=request)
        self.assertEqual(save.call_count, 1)
        self.assertEqual(retried.status_code, 200, retried.text)
        response = retried.json()
        assert_response(response)
        assert_interrupted(session.character, session.world_state)
        committed = self.store.get_campaign(campaign_id)
        self.assertEqual(len(committed.history), len(stored_before.history) + 1)
        engine_save = committed.payload["engine_save"]
        assert_interrupted(engine_save["player"], engine_save["world_state"])
        self.assertEqual(engine_save, session.serialize_game_state())
        receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, request["action_id"]))
        self.assertEqual(receipt["response"], response)

        async def assert_replay(http, manager, store, sid):
            active_record = manager.get(sid)
            active = active_record.game_session
            stored_before_replay = store.get_campaign(campaign_id)
            engine_before = copy.deepcopy(active.serialize_game_state())
            rng = active.rng.getstate()
            messages = copy.deepcopy(active.messages)
            journal = copy.deepcopy(active_record.journal)
            memory = copy.deepcopy(active_record.narrative_memory)
            receipts = copy.deepcopy(active_record.turn_action_receipts)
            with patch.object(active, "resolve_species_trait_action",
                              side_effect=AssertionError("Replay executed another short rest")), \
                 patch.object(manager, "autosave_turn",
                              side_effect=AssertionError("Replay saved another turn")):
                replay = await http.post(
                    f"/api/game/sessions/{sid}/species-actions", json=request,
                )
            self.assertEqual(replay.status_code, 200, replay.text)
            self.assertEqual(replay.json(), {**response, "session_id": sid})
            assert_interrupted(active.character, active.world_state)
            self.assertEqual(active.serialize_game_state(), engine_before)
            self.assertEqual(active.rng.getstate(), rng)
            self.assertEqual(active.messages, messages)
            self.assertEqual(active_record.journal, journal)
            self.assertEqual(active_record.narrative_memory, memory)
            self.assertEqual(active_record.turn_action_receipts, receipts)
            self.assertEqual(store.get_campaign(campaign_id), stored_before_replay)
            self.assertEqual(store.get_turn_action(campaign_id, request["action_id"]), receipt)
            self.assertEqual(manager.get_turn_action(active_record, request["action_id"]), receipt)

        await assert_replay(self.http, self.manager, self.store, self.sid)
        reopened_store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        manager = SessionManager(session_factory=scene, campaign_store=reopened_store)
        app = v1.create_app(session_manager=manager,
                            ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test") as http:
            resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            restored_record = manager.get(sid)
            restored = restored_record.game_session
            self.assertIsNot(restored, session)
            assert_interrupted(restored.character, restored.world_state)
            self.assertEqual(restored.serialize_game_state(), engine_save)
            self.assertEqual(restored_record.journal, record.journal)
            reopened = reopened_store.get_campaign(campaign_id)
            self.assertEqual(reopened.payload["engine_save"], engine_save)
            self.assertEqual(reopened.history, committed.history)
            self.assertEqual(reopened_store.get_turn_action(campaign_id, request["action_id"]), receipt)
            for key in ("character", "campaign_time", "pending_event_decisions"):
                self.assertEqual(resumed.json()["state"][key], response["state"][key])
            await assert_replay(http, manager, reopened_store, sid)

    async def test_interrupted_orc_short_rest_repeated_save_failures_reopen_then_retry_and_replay(self):
        campaign_id = self.created["campaign_id"]
        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(
            species="Orc", race="Orc", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19, cantrips=["Fire Bolt"],
            spells=["Magic Missile", "Shield"], **{"class": "Wizard"},
        )
        game.initialize_species_trait_state(session=session)
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        spell_scope.initialize(session)
        session.world_state["spellcasting_v1"]["slots"]["1"] = 0
        session.world_state["spellcasting_v1"]["slot_turn"] = ["previous-combat", 1, 1]
        traits = copy.deepcopy(session.character["species_trait_state"])
        spells = copy.deepcopy(session.world_state["spellcasting_v1"])

        # Keep a real earlier receipt and nonzero clock through both rollbacks.
        prior_request = {"message": "5 dakika bekliyorum.", "action_id": str(uuid4())}
        prior = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=prior_request)
        self.assertEqual(prior.status_code, 200, prior.text)
        self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], 300)
        prior_receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, prior_request["action_id"]))
        self.assertEqual(prior_receipt["response"], prior.json())
        event(session, "repeated-orc-rest-stop", 1500, 1800, behavior="INTERRUPTIVE",
              requires_decision=True, summary="A visitor interrupts the short rest.",
              effects=[flag("repeated_orc_rest_encounter")])
        saved = await self.http.post(f"/api/game/campaigns/{campaign_id}/save")
        self.assertEqual(saved.status_code, 200, saved.text)
        baseline = copy.deepcopy(session.serialize_game_state())
        saved_history = copy.deepcopy(self.store.get_campaign(campaign_id).history)
        request = {"action": "short_rest", "action_id": str(uuid4())}

        def snapshot(active_record):
            active = active_record.game_session
            return copy.deepcopy((
                active.serialize_game_state(), active.rng.getstate(), active.messages,
                active_record.journal, active_record.narrative_memory,
                active_record.combat_history, active_record.turn_action_receipts,
            ))

        def assert_resources(character, world):
            self.assertEqual(character["species"], "Orc")
            self.assertEqual(character["species_trait_state"], traits)
            self.assertEqual(character["species_trait_state"]["adrenaline_rush_uses_remaining"], 0)
            self.assertEqual(character["current_hp"], 7)
            self.assertLess(character["current_hp"], character["max_hp"])
            self.assertEqual(world["spellcasting_v1"], spells)

        def assert_interrupted(character, world):
            assert_resources(character, world)
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], 1500)
            pending = events.pending_events(world)
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0]["event_id"], "repeated-orc-rest-stop")
            self.assertEqual(pending[0]["status"], "OCCURRED")
            self.assertEqual(pending[0]["decision_status"], "PENDING")
            self.assertEqual(pending[0]["canonical_result"]["effects_applied"], 1)
            self.assertTrue(world["flags"]["scheduled:repeated_orc_rest_encounter"])

        def assert_prior_receipt(manager, store, active_record):
            self.assertEqual(manager.get_turn_action(active_record, prior_request["action_id"]), prior_receipt)
            self.assertEqual(store.get_turn_action(campaign_id, prior_request["action_id"]), prior_receipt)

        async def assert_failed(http, manager, store, sid):
            active_record = manager.get(sid)
            active = active_record.game_session
            self.assertEqual(active.serialize_game_state(), baseline)
            before = snapshot(active_record)
            stored = store.get_campaign(campaign_id)

            def reject_save(*args, **kwargs):
                # Reject the actual atomic save after partial progress and effects.
                assert_interrupted(active.character, active.world_state)
                candidate = kwargs["turn_action_receipt"]
                self.assertEqual(candidate["action_id"], request["action_id"])
                self.assertEqual(candidate["response"]["result"]["action"], "short_rest")
                effects = candidate["response"]["result"]["effects"]
                self.assertFalse(effects["rest_completed"])
                self.assertTrue(effects["time_result"]["interrupted"])
                self.assertEqual(effects["time_result"]["elapsed_seconds"], 1200)
                self.assertEqual(effects["time_result"]["remaining_seconds"], 2400)
                raise CampaignStorageError("test repeated interrupted short rest save failure")

            with patch.object(store, "save_campaign", side_effect=reject_save) as save:
                failed = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
            self.assertEqual(save.call_count, 1)
            self.assertEqual(failed.status_code, 503, failed.text)
            self.assertEqual(snapshot(active_record), before)
            self.assertEqual(active.serialize_game_state(), baseline)
            assert_resources(active.character, active.world_state)
            self.assertEqual(active.world_state["campaign_time"]["elapsed_seconds"], 300)
            self.assertEqual(active.world_state["scheduled_events"][0]["status"], "PENDING")
            self.assertEqual(events.pending_events(active.world_state), [])
            self.assertNotIn("scheduled:repeated_orc_rest_encounter", active.world_state["flags"])
            self.assertEqual(store.get_campaign(campaign_id), stored)
            self.assertEqual(stored.history, saved_history)
            assert_prior_receipt(manager, store, active_record)
            self.assertNotIn(request["action_id"], active_record.turn_action_receipts)
            self.assertIsNone(manager.get_turn_action(active_record, request["action_id"]))
            self.assertIsNone(store.get_turn_action(campaign_id, request["action_id"]))

        await assert_failed(self.http, self.manager, self.store, self.sid)
        previous_session = session
        async with AsyncExitStack() as clients:
            # Each attempt must recover solely from disk, not the rolled-back owner.
            for attempt in range(2):
                store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
                manager = SessionManager(session_factory=scene, campaign_store=store)
                app = v1.create_app(session_manager=manager,
                                    ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
                http = await clients.enter_async_context(httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app), base_url="http://test",
                ))
                resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
                self.assertEqual(resumed.status_code, 200, resumed.text)
                sid = resumed.json()["session_id"]
                active_record = manager.get(sid)
                active = active_record.game_session
                self.assertIsNot(active, previous_session)
                previous_session = active
                self.assertEqual(active.serialize_game_state(), baseline)
                self.assertEqual(store.get_campaign(campaign_id).history, saved_history)
                assert_prior_receipt(manager, store, active_record)
                if attempt == 0:
                    await assert_failed(http, manager, store, sid)
                    continue

                with patch.object(active, "resolve_species_trait_action",
                                  wraps=active.resolve_species_trait_action) as resolve, \
                     patch.object(store, "save_campaign", wraps=store.save_campaign) as save:
                    retried = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
                self.assertEqual(retried.status_code, 200, retried.text)
                self.assertEqual(resolve.call_count, 1)
                self.assertEqual(save.call_count, 1)
                response = retried.json()
                effects = response["result"]["effects"]
                self.assertFalse(effects["rest_completed"])
                self.assertTrue(effects["time_result"]["interrupted"])
                self.assertEqual(effects["time_result"]["elapsed_seconds"], 1200)
                self.assertEqual(effects["time_result"]["remaining_seconds"], 2400)
                self.assertNotIn("adrenaline_rush_uses_refreshed", effects)
                assert_interrupted(active.character, active.world_state)
                assert_resources(response["state"]["character"], active.world_state)
                self.assertEqual(len(response["state"]["pending_event_decisions"]), 1)
                committed = store.get_campaign(campaign_id)
                self.assertEqual(committed.history[:-1], saved_history)
                self.assertEqual(len(committed.history), len(saved_history) + 1)
                self.assertEqual(committed.payload["engine_save"], active.serialize_game_state())
                assert_interrupted(committed.payload["engine_save"]["player"],
                                   committed.payload["engine_save"]["world_state"])
                receipt = copy.deepcopy(store.get_turn_action(campaign_id, request["action_id"]))
                self.assertEqual(receipt["response"], response)
                assert_prior_receipt(manager, store, active_record)

                before_replay = snapshot(active_record)
                with patch.object(active, "resolve_species_trait_action",
                                  side_effect=AssertionError("Replay executed another short rest")), \
                     patch.object(events, "_occur",
                                  side_effect=AssertionError("Replay reapplied encounter effects")), \
                     patch.object(manager, "autosave_turn",
                                  side_effect=AssertionError("Replay saved another turn")):
                    replay = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
                self.assertEqual(replay.status_code, 200, replay.text)
                self.assertEqual(replay.json(), response)
                self.assertEqual(snapshot(active_record), before_replay)
                assert_interrupted(active.character, active.world_state)
                self.assertEqual(store.get_campaign(campaign_id), committed)
                self.assertEqual(store.get_turn_action(campaign_id, request["action_id"]), receipt)
                self.assertEqual(manager.get_turn_action(active_record, request["action_id"]), receipt)
                assert_prior_receipt(manager, store, active_record)

    async def test_interrupted_orc_short_rest_receipt_sql_failures_reopen_then_retry_and_replay(self):
        campaign_id = self.created["campaign_id"]
        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(
            species="Orc", race="Orc", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19, cantrips=["Fire Bolt"],
            spells=["Magic Missile", "Shield"], **{"class": "Wizard"},
        )
        game.initialize_species_trait_state(session=session)
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        session.character["species_trait_state"]["relentless_endurance_available"] = False
        spell_scope.initialize(session)
        session.world_state["spellcasting_v1"]["slots"]["1"] = 0
        session.world_state["spellcasting_v1"]["slot_turn"] = ["previous-combat", 1, 1]
        traits = copy.deepcopy(session.character["species_trait_state"])
        spells = copy.deepcopy(session.world_state["spellcasting_v1"])

        # Real history and an earlier receipt must survive the late SQL abort.
        prior_request = {"message": "5 dakika bekliyorum.", "action_id": str(uuid4())}
        prior = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=prior_request)
        self.assertEqual(prior.status_code, 200, prior.text)
        self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], 300)
        prior_receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, prior_request["action_id"]))
        self.assertEqual(prior_receipt["response"], prior.json())
        event(session, "sql-orc-short-rest-stop", 1500, 1800, behavior="INTERRUPTIVE",
              requires_decision=True, summary="A visitor interrupts the short rest.",
              effects=[flag("sql_orc_short_rest_encounter")])
        saved = await self.http.post(f"/api/game/campaigns/{campaign_id}/save")
        self.assertEqual(saved.status_code, 200, saved.text)
        baseline = copy.deepcopy(session.serialize_game_state())
        baseline_rng = session.rng.getstate()
        saved_history = copy.deepcopy(self.store.get_campaign(campaign_id).history)
        self.assertTrue(saved_history)
        request = {"action": "short_rest", "action_id": str(uuid4())}

        def snapshot(active_record):
            active = active_record.game_session
            return copy.deepcopy((
                active.serialize_game_state(), active.rng.getstate(), active.messages,
                active_record.journal, active_record.narrative_memory,
                active_record.combat_history, active_record.turn_action_receipts,
            ))

        def database_snapshot(store):
            with closing(store._connect()) as db:
                return tuple(db.iterdump())

        def assert_resources(character, world):
            self.assertEqual(character["species"], "Orc")
            self.assertEqual(character["current_hp"], 7)
            self.assertLess(character["current_hp"], character["max_hp"])
            self.assertEqual(character["species_trait_state"], traits)
            self.assertEqual(character["species_trait_state"]["adrenaline_rush_uses_remaining"], 0)
            self.assertEqual(world["spellcasting_v1"], spells)

        def assert_interrupted(character, world):
            assert_resources(character, world)
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], 1500)
            pending = events.pending_events(world)
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0]["event_id"], "sql-orc-short-rest-stop")
            self.assertEqual(pending[0]["status"], "OCCURRED")
            self.assertEqual(pending[0]["decision_status"], "PENDING")
            self.assertEqual(pending[0]["canonical_result"]["effects_applied"], 1)
            self.assertTrue(world["flags"]["scheduled:sql_orc_short_rest_encounter"])

        def assert_response(response):
            self.assertEqual(response["action_id"], request["action_id"])
            self.assertEqual(response["result"]["action"], "short_rest")
            effects = response["result"]["effects"]
            self.assertFalse(effects["rest_completed"])
            self.assertNotIn("adrenaline_rush_uses_refreshed", effects)
            self.assertTrue(effects["time_result"]["interrupted"])
            self.assertEqual(effects["time_result"]["elapsed_seconds"], 1200)
            self.assertEqual(effects["time_result"]["remaining_seconds"], 2400)
            self.assertEqual(response["state"]["character"]["current_hp"], 7)
            self.assertEqual(response["state"]["character"]["species_trait_state"], traits)
            pending = response["state"]["pending_event_decisions"]
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0]["summary"], "A visitor interrupts the short rest.")

        def assert_prior_receipt(manager, store, active_record):
            self.assertEqual(manager.get_turn_action(active_record, prior_request["action_id"]), prior_receipt)
            self.assertEqual(store.get_turn_action(campaign_id, prior_request["action_id"]), prior_receipt)

        # Run the actual campaign/history writes, then fail receipt insertion.
        # The trigger persists across independent store and manager owners.
        with closing(self.store._connect()) as db:
            db.execute("""CREATE TRIGGER reject_short_rest_receipt
                          BEFORE INSERT ON campaign_turn_actions
                          BEGIN SELECT RAISE(ABORT, 'injected short rest receipt failure'); END""")

        async def assert_failed(http, manager, store, sid):
            active_record = manager.get(sid)
            active = active_record.game_session
            self.assertEqual(active.serialize_game_state(), baseline)
            self.assertEqual(active.rng.getstate(), baseline_rng)
            before = snapshot(active_record)
            # Resume may refresh timestamps; compare writes after that boundary.
            stored = store.get_campaign(campaign_id)
            database_before = database_snapshot(store)
            with patch.object(active, "resolve_species_trait_action",
                              wraps=active.resolve_species_trait_action) as resolve, \
                 patch.object(events, "_occur", wraps=events._occur) as occur, \
                 patch.object(store, "save_campaign", wraps=store.save_campaign) as save:
                failed = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
            self.assertEqual(failed.status_code, 503, failed.text)
            self.assertEqual(resolve.call_count, 1)
            self.assertEqual(occur.call_count, 1)
            self.assertEqual(save.call_count, 1)
            candidate = save.call_args.kwargs["turn_action_receipt"]
            self.assertEqual(candidate["action_id"], request["action_id"])
            assert_response(candidate["response"])
            self.assertEqual(snapshot(active_record), before)
            self.assertEqual(active.serialize_game_state(), baseline)
            assert_resources(active.character, active.world_state)
            self.assertEqual(active.world_state["campaign_time"]["elapsed_seconds"], 300)
            self.assertEqual(active.world_state["scheduled_events"][0]["status"], "PENDING")
            self.assertEqual(events.pending_events(active.world_state), [])
            self.assertNotIn("scheduled:sql_orc_short_rest_encounter", active.world_state["flags"])
            self.assertEqual(store.get_campaign(campaign_id), stored)
            self.assertEqual(database_snapshot(store), database_before)
            self.assertEqual(stored.history, saved_history)
            assert_prior_receipt(manager, store, active_record)
            self.assertNotIn(request["action_id"], active_record.turn_action_receipts)
            self.assertIsNone(manager.get_turn_action(active_record, request["action_id"]))
            self.assertIsNone(store.get_turn_action(campaign_id, request["action_id"]))

        await assert_failed(self.http, self.manager, self.store, self.sid)
        previous_session = session
        response = receipt = committed = None
        async with AsyncExitStack() as clients:
            # Fail with fresh owners, retry from disk, then reopen the commit.
            for attempt in range(3):
                store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
                manager = SessionManager(session_factory=scene, campaign_store=store)
                app = v1.create_app(session_manager=manager,
                                    ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
                http = await clients.enter_async_context(httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app), base_url="http://test",
                ))
                resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
                self.assertEqual(resumed.status_code, 200, resumed.text)
                sid = resumed.json()["session_id"]
                active_record = manager.get(sid)
                active = active_record.game_session
                self.assertIsNot(active, previous_session)
                previous_session = active
                assert_prior_receipt(manager, store, active_record)
                if attempt == 0:
                    self.assertEqual(store.get_campaign(campaign_id).payload["engine_save"], baseline)
                    self.assertEqual(store.get_campaign(campaign_id).history, saved_history)
                    await assert_failed(http, manager, store, sid)
                    with closing(store._connect()) as db:
                        db.execute("DROP TRIGGER reject_short_rest_receipt")
                    continue

                if attempt == 1:
                    self.assertEqual(active.serialize_game_state(), baseline)
                    self.assertEqual(active.rng.getstate(), baseline_rng)
                    with patch.object(active, "resolve_species_trait_action",
                                      wraps=active.resolve_species_trait_action) as resolve, \
                         patch.object(events, "_occur", wraps=events._occur) as occur, \
                         patch.object(store, "save_campaign", wraps=store.save_campaign) as save:
                        retried = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
                    self.assertEqual(retried.status_code, 200, retried.text)
                    self.assertEqual(resolve.call_count, 1)
                    self.assertEqual(occur.call_count, 1)
                    self.assertEqual(save.call_count, 1)
                    response = retried.json()
                    assert_response(response)
                    committed = store.get_campaign(campaign_id)
                    self.assertEqual(committed.history[:-1], saved_history)
                    self.assertEqual(len(committed.history), len(saved_history) + 1)
                    self.assertEqual(committed.payload["engine_save"], active.serialize_game_state())
                    receipt = copy.deepcopy(store.get_turn_action(campaign_id, request["action_id"]))
                    self.assertEqual(receipt["response"], response)
                else:
                    self.assertEqual(active.serialize_game_state(), committed.payload["engine_save"])
                    self.assertEqual(store.get_campaign(campaign_id).history, committed.history)

                assert_interrupted(active.character, active.world_state)
                assert_interrupted(committed.payload["engine_save"]["player"],
                                   committed.payload["engine_save"]["world_state"])
                before_replay = snapshot(active_record)
                stored_before_replay = store.get_campaign(campaign_id)
                database_before_replay = database_snapshot(store)
                expected = copy.deepcopy(response)
                expected["session_id"] = sid
                with patch.object(active, "resolve_species_trait_action",
                                  side_effect=AssertionError("Replay executed another short rest")), \
                     patch.object(events, "_occur",
                                  side_effect=AssertionError("Replay reapplied encounter effects")), \
                     patch.object(manager, "autosave_turn",
                                  side_effect=AssertionError("Replay saved another turn")), \
                     patch.object(store, "save_campaign",
                                  side_effect=AssertionError("Replay wrote the campaign")):
                    replay = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
                self.assertEqual(replay.status_code, 200, replay.text)
                self.assertEqual(replay.json(), expected)
                self.assertEqual(snapshot(active_record), before_replay)
                self.assertEqual(store.get_campaign(campaign_id), stored_before_replay)
                self.assertEqual(database_snapshot(store), database_before_replay)
                self.assertEqual(store.get_turn_action(campaign_id, request["action_id"]), receipt)
                self.assertEqual(manager.get_turn_action(active_record, request["action_id"]), receipt)
                assert_prior_receipt(manager, store, active_record)

    async def test_completed_orc_short_rest_receipt_sql_failure_reopens_retries_and_replays(self):
        campaign_id = self.created["campaign_id"]
        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(
            species="Orc", race="Orc", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19,
        )
        game.initialize_species_trait_state(session=session)
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        session.character["species_trait_state"]["relentless_endurance_available"] = False
        depleted_traits = copy.deepcopy(session.character["species_trait_state"])
        recovered_traits = {**depleted_traits, "adrenaline_rush_uses_remaining": 2}

        # Seed genuine history and a receipt before rejecting only the new rest.
        prior_request = {"message": "5 dakika bekliyorum.", "action_id": str(uuid4())}
        prior = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=prior_request)
        self.assertEqual(prior.status_code, 200, prior.text)
        prior_receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, prior_request["action_id"]))
        self.assertEqual(prior_receipt["response"], prior.json())
        baseline = copy.deepcopy(session.serialize_game_state())
        baseline_rng = session.rng.getstate()
        saved_history = copy.deepcopy(self.store.get_campaign(campaign_id).history)
        self.assertTrue(saved_history)
        self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], 300)
        request = {"action": "short_rest", "action_id": str(uuid4())}

        def snapshot(active_record):
            active = active_record.game_session
            return copy.deepcopy((
                active.serialize_game_state(), active.rng.getstate(), active.messages,
                active_record.journal, active_record.narrative_memory,
                active_record.combat_history, active_record.turn_action_receipts,
            ))

        def database_snapshot(store):
            with closing(store._connect()) as db:
                return tuple(db.iterdump())

        def assert_recovered(character, world):
            self.assertEqual(character["species"], "Orc")
            self.assertEqual(character["current_hp"], 7)
            self.assertEqual(character["species_trait_state"], recovered_traits)
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], 3900)
            self.assertEqual(events.pending_events(world), [])

        def assert_response(response):
            self.assertEqual(response["action_id"], request["action_id"])
            self.assertEqual(response["result"]["action"], "short_rest")
            effects = response["result"]["effects"]
            self.assertEqual(effects["adrenaline_rush_uses_refreshed"], 2)
            self.assertFalse(effects["time_result"]["interrupted"])
            self.assertEqual(effects["time_result"]["elapsed_seconds"], 3600)
            self.assertEqual(response["state"]["character"]["species_trait_state"], recovered_traits)
            self.assertEqual(response["state"]["character"]["current_hp"], 7)
            self.assertEqual(response["state"]["pending_event_decisions"], [])

        def assert_prior_receipt(manager, store, active_record):
            self.assertEqual(manager.get_turn_action(active_record, prior_request["action_id"]), prior_receipt)
            self.assertEqual(store.get_turn_action(campaign_id, prior_request["action_id"]), prior_receipt)

        # The real transaction writes campaign/history before this late abort.
        with closing(self.store._connect()) as db:
            db.execute("""CREATE TRIGGER reject_completed_short_rest_receipt
                          BEFORE INSERT ON campaign_turn_actions
                          BEGIN SELECT RAISE(ABORT, 'injected completed rest receipt failure'); END""")

        async def assert_failed(http, manager, store, sid):
            active_record = manager.get(sid)
            active = active_record.game_session
            self.assertEqual(active.serialize_game_state(), baseline)
            self.assertEqual(active.rng.getstate(), baseline_rng)
            before = snapshot(active_record)
            stored = store.get_campaign(campaign_id)
            database_before = database_snapshot(store)
            real_save = store.save_campaign

            def observe_save(*args, **kwargs):
                # Prove recovery actually happened before SQLite rejected it.
                assert_recovered(active.character, active.world_state)
                candidate = kwargs["turn_action_receipt"]
                self.assertEqual(candidate["action_id"], request["action_id"])
                assert_response(candidate["response"])
                return real_save(*args, **kwargs)

            with patch.object(active, "resolve_species_trait_action",
                              wraps=active.resolve_species_trait_action) as resolve, \
                 patch.object(store, "save_campaign", side_effect=observe_save) as save:
                failed = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
            self.assertEqual(failed.status_code, 503, failed.text)
            self.assertEqual(resolve.call_count, 1)
            self.assertEqual(save.call_count, 1)
            self.assertEqual(snapshot(active_record), before)
            self.assertEqual(active.serialize_game_state(), baseline)
            self.assertEqual(active.character["species_trait_state"], depleted_traits)
            self.assertEqual(active.world_state["campaign_time"]["elapsed_seconds"], 300)
            self.assertEqual(active.rng.getstate(), baseline_rng)
            self.assertEqual(store.get_campaign(campaign_id), stored)
            self.assertEqual(stored.payload["engine_save"], baseline)
            self.assertEqual(stored.history, saved_history)
            self.assertEqual(database_snapshot(store), database_before)
            assert_prior_receipt(manager, store, active_record)
            self.assertNotIn(request["action_id"], active_record.turn_action_receipts)
            self.assertIsNone(manager.get_turn_action(active_record, request["action_id"]))
            self.assertIsNone(store.get_turn_action(campaign_id, request["action_id"]))

        await assert_failed(self.http, self.manager, self.store, self.sid)
        previous_session = session
        response = receipt = committed = None
        async with AsyncExitStack() as clients:
            # Reproduce the abort with fresh owners, retry from disk, and reopen.
            for attempt in range(3):
                store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
                manager = SessionManager(session_factory=scene, campaign_store=store)
                app = v1.create_app(session_manager=manager,
                                    ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
                http = await clients.enter_async_context(httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app), base_url="http://test",
                ))
                resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
                self.assertEqual(resumed.status_code, 200, resumed.text)
                sid = resumed.json()["session_id"]
                active_record = manager.get(sid)
                active = active_record.game_session
                self.assertIsNot(active, previous_session)
                previous_session = active
                assert_prior_receipt(manager, store, active_record)
                if attempt == 0:
                    await assert_failed(http, manager, store, sid)
                    with closing(store._connect()) as db:
                        db.execute("DROP TRIGGER reject_completed_short_rest_receipt")
                    continue

                if attempt == 1:
                    self.assertEqual(active.serialize_game_state(), baseline)
                    self.assertEqual(active.rng.getstate(), baseline_rng)
                    with patch.object(active, "resolve_species_trait_action",
                                      wraps=active.resolve_species_trait_action) as resolve, \
                         patch.object(store, "save_campaign", wraps=store.save_campaign) as save:
                        retried = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
                    self.assertEqual(retried.status_code, 200, retried.text)
                    self.assertEqual(resolve.call_count, 1)
                    self.assertEqual(save.call_count, 1)
                    response = retried.json()
                    assert_response(response)
                    committed = store.get_campaign(campaign_id)
                    self.assertEqual(committed.history[:-1], saved_history)
                    self.assertEqual(len(committed.history), len(saved_history) + 1)
                    self.assertEqual(committed.payload["engine_save"], active.serialize_game_state())
                    receipt = copy.deepcopy(store.get_turn_action(campaign_id, request["action_id"]))
                    self.assertEqual(receipt["response"], response)
                else:
                    self.assertEqual(active.serialize_game_state(), committed.payload["engine_save"])
                    self.assertEqual(store.get_campaign(campaign_id).history, committed.history)

                assert_recovered(active.character, active.world_state)
                assert_recovered(committed.payload["engine_save"]["player"],
                                 committed.payload["engine_save"]["world_state"])
                self.assertEqual(active.rng.getstate(), baseline_rng)
                before_replay = snapshot(active_record)
                stored_before_replay = store.get_campaign(campaign_id)
                database_before_replay = database_snapshot(store)
                expected = copy.deepcopy(response)
                expected["session_id"] = sid
                with patch.object(active, "resolve_species_trait_action",
                                  side_effect=AssertionError("Replay repeated recovery")), \
                     patch.object(active, "advance_campaign_time",
                                  side_effect=AssertionError("Replay advanced time")), \
                     patch.object(events, "_occur",
                                  side_effect=AssertionError("Replay applied event effects")), \
                     patch.object(manager, "autosave_turn",
                                  side_effect=AssertionError("Replay saved another turn")), \
                     patch.object(store, "save_campaign",
                                  side_effect=AssertionError("Replay wrote the campaign")):
                    replay = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
                self.assertEqual(replay.status_code, 200, replay.text)
                self.assertEqual(replay.json(), expected)
                self.assertEqual(snapshot(active_record), before_replay)
                self.assertEqual(store.get_campaign(campaign_id), stored_before_replay)
                self.assertEqual(database_snapshot(store), database_before_replay)
                self.assertEqual(store.get_turn_action(campaign_id, request["action_id"]), receipt)
                self.assertEqual(manager.get_turn_action(active_record, request["action_id"]), receipt)
                assert_prior_receipt(manager, store, active_record)

    async def test_completed_long_rest_receipt_sql_failure_reopens_retries_and_replays(self):
        campaign_id = self.created["campaign_id"]
        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(
            species="Orc", race="Orc", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19, cantrips=["Fire Bolt"],
            spells=["Magic Missile", "Shield"], **{"class": "Wizard"},
        )
        game.initialize_species_trait_state(session=session)
        full_traits = copy.deepcopy(session.character["species_trait_state"])
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        session.character["species_trait_state"]["relentless_endurance_available"] = False
        depleted_traits = copy.deepcopy(session.character["species_trait_state"])
        spell_scope.initialize(session)
        full_slots = copy.deepcopy(session.world_state["spellcasting_v1"]["slots"])
        self.assertEqual(full_slots, {"1": 2})
        session.world_state["spellcasting_v1"]["slots"]["1"] = 0
        session.world_state["spellcasting_v1"]["slot_turn"] = ["previous-combat", 1, 1]
        depleted_spells = copy.deepcopy(session.world_state["spellcasting_v1"])

        # Persist depleted resources with real history and a prior action receipt.
        prior_request = {"message": "5 dakika bekliyorum.", "action_id": str(uuid4())}
        prior = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=prior_request)
        self.assertEqual(prior.status_code, 200, prior.text)
        prior_receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, prior_request["action_id"]))
        self.assertEqual(prior_receipt["response"], prior.json())
        baseline = copy.deepcopy(session.serialize_game_state())
        baseline_rng = session.rng.getstate()
        saved_history = copy.deepcopy(self.store.get_campaign(campaign_id).history)
        self.assertTrue(saved_history)
        self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], 300)
        self.assertNotEqual(depleted_traits, full_traits)
        request = {"action": "long_rest", "action_id": str(uuid4())}

        def snapshot(active_record):
            active = active_record.game_session
            return copy.deepcopy((
                active.serialize_game_state(), active.rng.getstate(), active.messages,
                active_record.journal, active_record.narrative_memory,
                active_record.combat_history, active_record.turn_action_receipts,
            ))

        def database_snapshot(store):
            with closing(store._connect()) as db:
                return tuple(db.iterdump())

        def assert_recovered(character, world):
            self.assertEqual(character["current_hp"], 19)
            self.assertEqual(character["species_trait_state"], full_traits)
            self.assertEqual(world["spellcasting_v1"]["slots"], full_slots)
            self.assertEqual(world["spellcasting_v1"]["slot_turn"], depleted_spells["slot_turn"])
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], 300 + 8 * 3600)
            self.assertEqual(events.pending_events(world), [])

        def assert_response(response):
            self.assertEqual(response["action_id"], request["action_id"])
            self.assertEqual(response["result"]["action"], "long_rest")
            time_result = response["result"]["effects"]["time_result"]
            self.assertFalse(time_result["interrupted"])
            self.assertEqual(time_result["elapsed_seconds"], 8 * 3600)
            self.assertEqual(response["state"]["character"]["current_hp"], 19)
            self.assertEqual(response["state"]["character"]["species_trait_state"], full_traits)
            self.assertEqual(response["state"]["spellcasting"]["slots"], full_slots)
            self.assertEqual(response["state"]["pending_event_decisions"], [])

        def assert_prior_receipt(manager, store, active_record):
            self.assertEqual(manager.get_turn_action(active_record, prior_request["action_id"]), prior_receipt)
            self.assertEqual(store.get_turn_action(campaign_id, prior_request["action_id"]), prior_receipt)

        # Reject the receipt inside the real transaction after campaign/history
        # writes, not at a mocked save boundary or because of competing owners.
        with closing(self.store._connect()) as db:
            db.execute("""CREATE TRIGGER reject_completed_long_rest_receipt
                          BEFORE INSERT ON campaign_turn_actions
                          BEGIN SELECT RAISE(ABORT, 'injected completed long rest receipt failure'); END""")

        async def assert_failed(http, manager, store, sid):
            active_record = manager.get(sid)
            active = active_record.game_session
            self.assertEqual(active.serialize_game_state(), baseline)
            self.assertEqual(active.rng.getstate(), baseline_rng)
            before = snapshot(active_record)
            # Resume may refresh metadata; compare against the reopened owner.
            stored = store.get_campaign(campaign_id)
            database_before = database_snapshot(store)
            real_save = store.save_campaign

            def observe_save(*args, **kwargs):
                # HP, spell slots and both species resources have recovered
                # speculatively before SQLite rejects the receipt insertion.
                assert_recovered(active.character, active.world_state)
                candidate = kwargs["turn_action_receipt"]
                self.assertEqual(candidate["action_id"], request["action_id"])
                assert_response(candidate["response"])
                return real_save(*args, **kwargs)

            with patch.object(active, "resolve_species_trait_action",
                              wraps=active.resolve_species_trait_action) as resolve, \
                 patch.object(store, "save_campaign", side_effect=observe_save) as save:
                failed = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
            self.assertEqual(failed.status_code, 503, failed.text)
            self.assertEqual(resolve.call_count, 1)
            self.assertEqual(save.call_count, 1)
            self.assertEqual(snapshot(active_record), before)
            self.assertEqual(active.serialize_game_state(), baseline)
            self.assertEqual(active.character["current_hp"], 7)
            self.assertEqual(active.character["species_trait_state"], depleted_traits)
            self.assertEqual(active.world_state["spellcasting_v1"], depleted_spells)
            self.assertEqual(active.world_state["campaign_time"]["elapsed_seconds"], 300)
            self.assertEqual(active.rng.getstate(), baseline_rng)
            self.assertEqual(store.get_campaign(campaign_id), stored)
            self.assertEqual(stored.payload["engine_save"], baseline)
            self.assertEqual(stored.history, saved_history)
            self.assertEqual(database_snapshot(store), database_before)
            assert_prior_receipt(manager, store, active_record)
            self.assertNotIn(request["action_id"], active_record.turn_action_receipts)
            self.assertIsNone(manager.get_turn_action(active_record, request["action_id"]))
            self.assertIsNone(store.get_turn_action(campaign_id, request["action_id"]))

        await assert_failed(self.http, self.manager, self.store, self.sid)
        previous_session = session
        response = receipt = committed = None
        async with AsyncExitStack() as clients:
            # Confirm rollback on disk, retry once from another fresh owner,
            # then reopen the committed recovery for an exact receipt replay.
            for attempt in range(3):
                store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
                manager = SessionManager(session_factory=scene, campaign_store=store)
                app = v1.create_app(session_manager=manager,
                                    ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
                http = await clients.enter_async_context(httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app), base_url="http://test",
                ))
                resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
                self.assertEqual(resumed.status_code, 200, resumed.text)
                sid = resumed.json()["session_id"]
                active_record = manager.get(sid)
                active = active_record.game_session
                self.assertIsNot(active, previous_session)
                previous_session = active
                assert_prior_receipt(manager, store, active_record)
                if attempt == 0:
                    await assert_failed(http, manager, store, sid)
                    with closing(store._connect()) as db:
                        db.execute("DROP TRIGGER reject_completed_long_rest_receipt")
                    continue

                if attempt == 1:
                    self.assertEqual(active.serialize_game_state(), baseline)
                    self.assertEqual(active.rng.getstate(), baseline_rng)
                    with patch.object(active, "resolve_species_trait_action",
                                      wraps=active.resolve_species_trait_action) as resolve, \
                         patch.object(store, "save_campaign", wraps=store.save_campaign) as save:
                        retried = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
                    self.assertEqual(retried.status_code, 200, retried.text)
                    self.assertEqual(resolve.call_count, 1)
                    self.assertEqual(save.call_count, 1)
                    response = retried.json()
                    assert_response(response)
                    committed = store.get_campaign(campaign_id)
                    self.assertEqual(committed.history[:-1], saved_history)
                    self.assertEqual(len(committed.history), len(saved_history) + 1)
                    self.assertEqual(committed.payload["engine_save"], active.serialize_game_state())
                    receipt = copy.deepcopy(store.get_turn_action(campaign_id, request["action_id"]))
                    self.assertEqual(receipt["response"], response)
                else:
                    self.assertEqual(active.serialize_game_state(), committed.payload["engine_save"])
                    self.assertEqual(store.get_campaign(campaign_id).history, committed.history)

                assert_recovered(active.character, active.world_state)
                assert_recovered(committed.payload["engine_save"]["player"],
                                 committed.payload["engine_save"]["world_state"])
                self.assertEqual(active.rng.getstate(), baseline_rng)
                before_replay = snapshot(active_record)
                stored_before_replay = store.get_campaign(campaign_id)
                database_before_replay = database_snapshot(store)
                expected = copy.deepcopy(response)
                expected["session_id"] = sid
                with patch.object(active, "resolve_species_trait_action",
                                  side_effect=AssertionError("Replay repeated long-rest recovery")), \
                     patch.object(active, "advance_campaign_time",
                                  side_effect=AssertionError("Replay advanced time")), \
                     patch.object(events, "_occur",
                                  side_effect=AssertionError("Replay applied event effects")), \
                     patch.object(manager, "autosave_turn",
                                  side_effect=AssertionError("Replay saved another turn")), \
                     patch.object(store, "save_campaign",
                                  side_effect=AssertionError("Replay wrote the campaign")):
                    replay = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
                self.assertEqual(replay.status_code, 200, replay.text)
                self.assertEqual(replay.json(), expected)
                self.assertEqual(snapshot(active_record), before_replay)
                self.assertEqual(store.get_campaign(campaign_id), stored_before_replay)
                self.assertEqual(database_snapshot(store), database_before_replay)
                self.assertEqual(store.get_turn_action(campaign_id, request["action_id"]), receipt)
                self.assertEqual(manager.get_turn_action(active_record, request["action_id"]), receipt)
                assert_prior_receipt(manager, store, active_record)

    async def test_interrupted_long_rest_failed_autosave_rolls_back_then_retries_and_reopens(self):
        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(
            species="Human", race="Human", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19, cantrips=["Fire Bolt"],
            spells=["Magic Missile", "Shield"], **{"class": "Wizard"},
        )
        game.initialize_species_trait_state(session=session)
        spell_scope.initialize(session)
        session.world_state["spellcasting_v1"]["slots"]["1"] = 0
        session.world_state["spellcasting_v1"]["slot_turn"] = ["previous-combat", 1, 1]
        event(session, "failed-rest-stop", 1200, 1800, behavior="INTERRUPTIVE",
              requires_decision=True, summary="A visitor needs a decision.",
              effects=[flag("failed_rest_encounter")])
        campaign_id = self.created["campaign_id"]
        saved = await self.http.post(f"/api/game/campaigns/{campaign_id}/save")
        self.assertEqual(saved.status_code, 200, saved.text)
        before = copy.deepcopy(session.serialize_game_state())
        hp = session.character["current_hp"]
        spells = copy.deepcopy(session.world_state["spellcasting_v1"])
        clock_before = copy.deepcopy(session.world_state["campaign_time"])
        events_before = copy.deepcopy(session.world_state["scheduled_events"])
        rng = session.rng.getstate()
        messages = copy.deepcopy(session.messages)
        journal = copy.deepcopy(record.journal)
        memory = copy.deepcopy(record.narrative_memory)
        stored = self.store.get_campaign(campaign_id)
        request = {"action": "long_rest", "action_id": str(uuid4())}
        path = f"/api/game/sessions/{self.sid}/species-actions"

        def assert_interrupted(character, world):
            self.assertEqual(character["current_hp"], hp)
            self.assertLess(character["current_hp"], character["max_hp"])
            self.assertEqual(world["spellcasting_v1"], spells)
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], 1200)
            pending = events.pending_events(world)
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0]["event_id"], "failed-rest-stop")
            self.assertEqual(pending[0]["status"], "OCCURRED")
            self.assertEqual(pending[0]["decision_status"], "PENDING")
            self.assertEqual(pending[0]["canonical_result"]["effects_applied"], 1)
            self.assertTrue(world["flags"]["scheduled:failed_rest_encounter"])

        def reject_interrupted_rest(*args, **kwargs):
            # Reject only after the engine has reached the decision and applied its event.
            assert_interrupted(session.character, session.world_state)
            receipt = kwargs["turn_action_receipt"]
            self.assertEqual(receipt["action_id"], request["action_id"])
            self.assertFalse(receipt["response"]["result"]["effects"]["rest_completed"])
            raise CampaignStorageError("test interrupted rest autosave failure")

        with patch.object(self.store, "save_campaign", side_effect=reject_interrupted_rest) as save:
            failed = await self.http.post(path, json=request)
        self.assertEqual(save.call_count, 1)
        self.assertEqual(failed.status_code, 503, failed.text)
        self.assertEqual(session.character["current_hp"], hp)
        self.assertEqual(session.world_state["spellcasting_v1"], spells)
        self.assertEqual(session.world_state["campaign_time"], clock_before)
        self.assertEqual(session.world_state["scheduled_events"], events_before)
        self.assertEqual(events.pending_events(session.world_state), [])
        self.assertNotIn("scheduled:failed_rest_encounter", session.world_state["flags"])
        self.assertEqual(session.serialize_game_state(), before)
        self.assertEqual(session.rng.getstate(), rng)
        self.assertEqual(session.messages, messages)
        self.assertEqual(record.journal, journal)
        self.assertEqual(record.narrative_memory, memory)
        self.assertEqual(self.store.get_campaign(campaign_id), stored)
        self.assertIsNone(self.manager.get_turn_action(record, request["action_id"]))
        self.assertIsNone(self.store.get_turn_action(campaign_id, request["action_id"]))
        self.assertNotIn(request["action_id"], record.turn_action_receipts)

        retried = await self.http.post(path, json=request)
        self.assertEqual(retried.status_code, 200, retried.text)
        response = retried.json()
        self.assertFalse(response["result"]["effects"]["rest_completed"])
        assert_interrupted(session.character, session.world_state)
        persisted = self.store.get_campaign(campaign_id)
        self.assertEqual(len(persisted.history), len(stored.history) + 1)
        engine_save = persisted.payload["engine_save"]
        assert_interrupted(engine_save["player"], engine_save["world_state"])
        self.assertEqual(self.store.get_turn_action(campaign_id, request["action_id"])["response"],
                         response)

        store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        manager = SessionManager(session_factory=scene, campaign_store=store)
        app = v1.create_app(session_manager=manager,
                            ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test") as http:
            resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            restored_record = manager.get(sid)
            restored = restored_record.game_session
            self.assertIsNot(restored, session)
            assert_interrupted(restored.character, restored.world_state)
            for key in ("spellcasting_v1", "scheduled_events", "campaign_time"):
                self.assertEqual(restored.world_state[key], engine_save["world_state"][key])
            for key in ("spellcasting", "pending_event_decisions", "campaign_time"):
                self.assertEqual(resumed.json()["state"][key], response["state"][key])
            self.assertEqual(restored.rng.getstate(), session.rng.getstate())
            self.assertEqual(restored_record.journal, record.journal)
            self.assertEqual(manager.get_turn_action(restored_record, request["action_id"])["response"],
                             response)

    async def test_interrupted_long_rest_repeated_save_failures_reopen_then_retry_and_replay(self):
        campaign_id = self.created["campaign_id"]
        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(
            species="Orc", race="Orc", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19, cantrips=["Fire Bolt"],
            spells=["Magic Missile", "Shield"], **{"class": "Wizard"},
        )
        game.initialize_species_trait_state(session=session)
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        session.character["species_trait_state"]["relentless_endurance_available"] = False
        spell_scope.initialize(session)
        session.world_state["spellcasting_v1"]["slots"]["1"] = 0
        session.world_state["spellcasting_v1"]["slot_turn"] = ["previous-combat", 1, 1]
        traits = copy.deepcopy(session.character["species_trait_state"])
        spells = copy.deepcopy(session.world_state["spellcasting_v1"])

        # Seed real saved history and a receipt before either failed rest.
        prior_request = {"message": "5 dakika bekliyorum.", "action_id": str(uuid4())}
        prior = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=prior_request)
        self.assertEqual(prior.status_code, 200, prior.text)
        self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], 300)
        prior_receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, prior_request["action_id"]))
        self.assertEqual(prior_receipt["response"], prior.json())
        event(session, "repeated-long-rest-stop", 1500, 1800, behavior="INTERRUPTIVE",
              requires_decision=True, summary="A visitor interrupts the long rest.",
              effects=[flag("repeated_long_rest_encounter")])
        saved = await self.http.post(f"/api/game/campaigns/{campaign_id}/save")
        self.assertEqual(saved.status_code, 200, saved.text)
        baseline = copy.deepcopy(session.serialize_game_state())
        saved_history = copy.deepcopy(self.store.get_campaign(campaign_id).history)
        self.assertTrue(saved_history)
        request = {"action": "long_rest", "action_id": str(uuid4())}

        def snapshot(active_record):
            active = active_record.game_session
            return copy.deepcopy((
                active.serialize_game_state(), active.rng.getstate(), active.messages,
                active_record.journal, active_record.narrative_memory,
                active_record.combat_history, active_record.turn_action_receipts,
            ))

        def assert_resources(character, world):
            self.assertEqual(character["species"], "Orc")
            self.assertEqual(character["current_hp"], 7)
            self.assertLess(character["current_hp"], character["max_hp"])
            self.assertEqual(character["species_trait_state"], traits)
            self.assertEqual(character["species_trait_state"]["adrenaline_rush_uses_remaining"], 0)
            self.assertFalse(character["species_trait_state"]["relentless_endurance_available"])
            self.assertEqual(world["spellcasting_v1"], spells)

        def assert_interrupted(character, world):
            assert_resources(character, world)
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], 1500)
            pending = events.pending_events(world)
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0]["event_id"], "repeated-long-rest-stop")
            self.assertEqual(pending[0]["status"], "OCCURRED")
            self.assertEqual(pending[0]["decision_status"], "PENDING")
            self.assertEqual(pending[0]["canonical_result"]["effects_applied"], 1)
            self.assertTrue(world["flags"]["scheduled:repeated_long_rest_encounter"])

        def assert_response(response, active):
            self.assertEqual(response["result"]["action"], "long_rest")
            effects = response["result"]["effects"]
            self.assertFalse(effects["rest_completed"])
            self.assertTrue(effects["time_result"]["interrupted"])
            self.assertEqual(effects["time_result"]["elapsed_seconds"], 1200)
            self.assertEqual(effects["time_result"]["remaining_seconds"], 27600)
            assert_resources(response["state"]["character"], active.world_state)
            self.assertEqual(response["state"]["campaign_time"], clock.public_time(active.world_state))
            pending = response["state"]["pending_event_decisions"]
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0]["summary"], "A visitor interrupts the long rest.")

        def assert_prior_receipt(manager, store, active_record):
            self.assertEqual(manager.get_turn_action(active_record, prior_request["action_id"]), prior_receipt)
            self.assertEqual(store.get_turn_action(campaign_id, prior_request["action_id"]), prior_receipt)

        async def assert_failed(http, manager, store, sid):
            active_record = manager.get(sid)
            active = active_record.game_session
            self.assertEqual(active.serialize_game_state(), baseline)
            before = snapshot(active_record)
            stored = store.get_campaign(campaign_id)

            def reject_save(*args, **kwargs):
                # Fail at persistence only after mechanics and event effects ran.
                assert_interrupted(active.character, active.world_state)
                candidate = kwargs["turn_action_receipt"]
                self.assertEqual(candidate["action_id"], request["action_id"])
                assert_response(candidate["response"], active)
                raise CampaignStorageError("test repeated interrupted long rest save failure")

            with patch.object(store, "save_campaign", side_effect=reject_save) as save:
                failed = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
            self.assertEqual(save.call_count, 1)
            self.assertEqual(failed.status_code, 503, failed.text)
            self.assertEqual(snapshot(active_record), before)
            self.assertEqual(active.serialize_game_state(), baseline)
            assert_resources(active.character, active.world_state)
            self.assertEqual(active.world_state["campaign_time"], baseline["world_state"]["campaign_time"])
            self.assertEqual(active.world_state["scheduled_events"], baseline["world_state"]["scheduled_events"])
            self.assertEqual(events.pending_events(active.world_state), [])
            self.assertNotIn("scheduled:repeated_long_rest_encounter", active.world_state["flags"])
            self.assertEqual(store.get_campaign(campaign_id), stored)
            self.assertEqual(stored.history, saved_history)
            assert_prior_receipt(manager, store, active_record)
            self.assertNotIn(request["action_id"], active_record.turn_action_receipts)
            self.assertIsNone(manager.get_turn_action(active_record, request["action_id"]))
            self.assertIsNone(store.get_turn_action(campaign_id, request["action_id"]))

        await assert_failed(self.http, self.manager, self.store, self.sid)
        previous_session = session
        async with AsyncExitStack() as clients:
            # The second failure and successful retry each use fresh disk owners.
            for attempt in range(2):
                store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
                manager = SessionManager(session_factory=scene, campaign_store=store)
                app = v1.create_app(session_manager=manager,
                                    ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
                http = await clients.enter_async_context(httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app), base_url="http://test",
                ))
                resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
                self.assertEqual(resumed.status_code, 200, resumed.text)
                sid = resumed.json()["session_id"]
                active_record = manager.get(sid)
                active = active_record.game_session
                self.assertIsNot(active, previous_session)
                previous_session = active
                self.assertEqual(active.serialize_game_state(), baseline)
                self.assertEqual(store.get_campaign(campaign_id).payload["engine_save"], baseline)
                self.assertEqual(store.get_campaign(campaign_id).history, saved_history)
                assert_prior_receipt(manager, store, active_record)
                if attempt == 0:
                    await assert_failed(http, manager, store, sid)
                    continue

                with patch.object(active, "resolve_species_trait_action",
                                  wraps=active.resolve_species_trait_action) as resolve, \
                     patch.object(store, "save_campaign", wraps=store.save_campaign) as save:
                    retried = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
                self.assertEqual(retried.status_code, 200, retried.text)
                self.assertEqual(resolve.call_count, 1)
                self.assertEqual(save.call_count, 1)
                response = retried.json()
                assert_response(response, active)
                assert_interrupted(active.character, active.world_state)
                committed = store.get_campaign(campaign_id)
                self.assertEqual(committed.history[:-1], saved_history)
                self.assertEqual(len(committed.history), len(saved_history) + 1)
                self.assertEqual(committed.payload["engine_save"], active.serialize_game_state())
                assert_interrupted(committed.payload["engine_save"]["player"],
                                   committed.payload["engine_save"]["world_state"])
                receipt = copy.deepcopy(store.get_turn_action(campaign_id, request["action_id"]))
                self.assertEqual(receipt["response"], response)
                self.assertEqual(manager.get_turn_action(active_record, request["action_id"]), receipt)
                assert_prior_receipt(manager, store, active_record)

                before_replay = snapshot(active_record)
                with patch.object(active, "resolve_species_trait_action",
                                  side_effect=AssertionError("Replay executed another long rest")), \
                     patch.object(events, "_occur",
                                  side_effect=AssertionError("Replay reapplied encounter effects")), \
                     patch.object(manager, "autosave_turn",
                                  side_effect=AssertionError("Replay saved another turn")):
                    replay = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
                self.assertEqual(replay.status_code, 200, replay.text)
                self.assertEqual(replay.json(), response)
                self.assertEqual(snapshot(active_record), before_replay)
                assert_interrupted(active.character, active.world_state)
                self.assertEqual(store.get_campaign(campaign_id), committed)
                self.assertEqual(store.get_turn_action(campaign_id, request["action_id"]), receipt)
                self.assertEqual(manager.get_turn_action(active_record, request["action_id"]), receipt)
                assert_prior_receipt(manager, store, active_record)

    async def test_interrupted_long_rest_receipt_sql_failures_reopen_then_retry_and_replay(self):
        campaign_id = self.created["campaign_id"]
        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(
            species="Orc", race="Orc", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19, cantrips=["Fire Bolt"],
            spells=["Magic Missile", "Shield"], **{"class": "Wizard"},
        )
        game.initialize_species_trait_state(session=session)
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        session.character["species_trait_state"]["relentless_endurance_available"] = False
        spell_scope.initialize(session)
        session.world_state["spellcasting_v1"]["slots"]["1"] = 0
        session.world_state["spellcasting_v1"]["slot_turn"] = ["previous-combat", 1, 1]
        traits = copy.deepcopy(session.character["species_trait_state"])
        spells = copy.deepcopy(session.world_state["spellcasting_v1"])

        prior_request = {"message": "5 dakika bekliyorum.", "action_id": str(uuid4())}
        prior = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=prior_request)
        self.assertEqual(prior.status_code, 200, prior.text)
        self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], 300)
        prior_receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, prior_request["action_id"]))
        self.assertEqual(prior_receipt["response"], prior.json())
        event(session, "sql-long-rest-stop", 1500, 1800, behavior="INTERRUPTIVE",
              requires_decision=True, summary="A visitor interrupts the long rest.",
              effects=[flag("sql_long_rest_encounter")])
        saved = await self.http.post(f"/api/game/campaigns/{campaign_id}/save")
        self.assertEqual(saved.status_code, 200, saved.text)
        baseline = copy.deepcopy(session.serialize_game_state())
        saved_history = copy.deepcopy(self.store.get_campaign(campaign_id).history)
        self.assertTrue(saved_history)
        request = {"action": "long_rest", "action_id": str(uuid4())}

        def snapshot(active_record):
            active = active_record.game_session
            return copy.deepcopy((
                active.serialize_game_state(), active.rng.getstate(), active.messages,
                active_record.journal, active_record.narrative_memory,
                active_record.combat_history, active_record.turn_action_receipts,
            ))

        def assert_resources(character, world):
            self.assertEqual(character["current_hp"], 7)
            self.assertLess(character["current_hp"], character["max_hp"])
            self.assertEqual(character["species_trait_state"], traits)
            self.assertEqual(world["spellcasting_v1"], spells)

        def assert_interrupted(character, world):
            assert_resources(character, world)
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], 1500)
            pending = events.pending_events(world)
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0]["event_id"], "sql-long-rest-stop")
            self.assertEqual(pending[0]["status"], "OCCURRED")
            self.assertEqual(pending[0]["decision_status"], "PENDING")
            self.assertEqual(pending[0]["canonical_result"]["effects_applied"], 1)
            self.assertTrue(world["flags"]["scheduled:sql_long_rest_encounter"])

        def assert_response(response):
            self.assertEqual(response["action_id"], request["action_id"])
            self.assertEqual(response["result"]["action"], "long_rest")
            effects = response["result"]["effects"]
            self.assertFalse(effects["rest_completed"])
            self.assertTrue(effects["time_result"]["interrupted"])
            self.assertEqual(effects["time_result"]["elapsed_seconds"], 1200)
            self.assertEqual(effects["time_result"]["remaining_seconds"], 27600)
            self.assertEqual(response["state"]["character"]["current_hp"], 7)
            self.assertEqual(response["state"]["character"]["species_trait_state"], traits)
            pending = response["state"]["pending_event_decisions"]
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0]["summary"], "A visitor interrupts the long rest.")

        def assert_prior_receipt(manager, store, active_record):
            self.assertEqual(manager.get_turn_action(active_record, prior_request["action_id"]), prior_receipt)
            self.assertEqual(store.get_turn_action(campaign_id, prior_request["action_id"]), prior_receipt)

        # Abort inside the real transaction, after campaign/history writes.
        # This fault survives reopening and does not simulate a stale-owner race.
        with closing(self.store._connect()) as db:
            db.execute("""CREATE TRIGGER reject_long_rest_receipt
                          BEFORE INSERT ON campaign_turn_actions
                          BEGIN SELECT RAISE(ABORT, 'injected long rest receipt failure'); END""")

        async def assert_failed(http, manager, store, sid):
            active_record = manager.get(sid)
            active = active_record.game_session
            self.assertEqual(active.serialize_game_state(), baseline)
            before = snapshot(active_record)
            # Resume can refresh metadata; take this snapshot after reopening.
            stored = store.get_campaign(campaign_id)
            with patch.object(active, "resolve_species_trait_action",
                              wraps=active.resolve_species_trait_action) as resolve, \
                 patch.object(events, "_occur", wraps=events._occur) as occur, \
                 patch.object(store, "save_campaign", wraps=store.save_campaign) as save:
                failed = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
            self.assertEqual(failed.status_code, 503, failed.text)
            self.assertEqual(resolve.call_count, 1)
            self.assertEqual(occur.call_count, 1)
            self.assertEqual(save.call_count, 1)
            candidate = save.call_args.kwargs["turn_action_receipt"]
            self.assertEqual(candidate["action_id"], request["action_id"])
            assert_response(candidate["response"])
            self.assertEqual(snapshot(active_record), before)
            self.assertEqual(active.serialize_game_state(), baseline)
            assert_resources(active.character, active.world_state)
            self.assertEqual(events.pending_events(active.world_state), [])
            self.assertNotIn("scheduled:sql_long_rest_encounter", active.world_state["flags"])
            self.assertEqual(store.get_campaign(campaign_id), stored)
            self.assertEqual(stored.history, saved_history)
            assert_prior_receipt(manager, store, active_record)
            self.assertNotIn(request["action_id"], active_record.turn_action_receipts)
            self.assertIsNone(manager.get_turn_action(active_record, request["action_id"]))
            self.assertIsNone(store.get_turn_action(campaign_id, request["action_id"]))

        await assert_failed(self.http, self.manager, self.store, self.sid)
        previous_session = session
        response = receipt = committed = None
        async with AsyncExitStack() as clients:
            # Fail again under fresh owners, then retry and reopen the commit.
            for attempt in range(3):
                store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
                manager = SessionManager(session_factory=scene, campaign_store=store)
                app = v1.create_app(session_manager=manager,
                                    ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
                http = await clients.enter_async_context(httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app), base_url="http://test",
                ))
                resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
                self.assertEqual(resumed.status_code, 200, resumed.text)
                sid = resumed.json()["session_id"]
                active_record = manager.get(sid)
                active = active_record.game_session
                self.assertIsNot(active, previous_session)
                previous_session = active
                assert_prior_receipt(manager, store, active_record)
                if attempt == 0:
                    self.assertEqual(store.get_campaign(campaign_id).payload["engine_save"], baseline)
                    self.assertEqual(store.get_campaign(campaign_id).history, saved_history)
                    await assert_failed(http, manager, store, sid)
                    with closing(store._connect()) as db:
                        db.execute("DROP TRIGGER reject_long_rest_receipt")
                    continue

                if attempt == 1:
                    self.assertEqual(active.serialize_game_state(), baseline)
                    with patch.object(active, "resolve_species_trait_action",
                                      wraps=active.resolve_species_trait_action) as resolve, \
                         patch.object(events, "_occur", wraps=events._occur) as occur, \
                         patch.object(store, "save_campaign", wraps=store.save_campaign) as save:
                        retried = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
                    self.assertEqual(retried.status_code, 200, retried.text)
                    self.assertEqual(resolve.call_count, 1)
                    self.assertEqual(occur.call_count, 1)
                    self.assertEqual(save.call_count, 1)
                    response = retried.json()
                    assert_response(response)
                    committed = store.get_campaign(campaign_id)
                    self.assertEqual(committed.history[:-1], saved_history)
                    self.assertEqual(len(committed.history), len(saved_history) + 1)
                    self.assertEqual(committed.payload["engine_save"], active.serialize_game_state())
                    receipt = copy.deepcopy(store.get_turn_action(campaign_id, request["action_id"]))
                    self.assertEqual(receipt["response"], response)
                else:
                    self.assertEqual(active.serialize_game_state(), committed.payload["engine_save"])
                    self.assertEqual(store.get_campaign(campaign_id).history, committed.history)

                assert_interrupted(active.character, active.world_state)
                assert_interrupted(committed.payload["engine_save"]["player"],
                                   committed.payload["engine_save"]["world_state"])
                before_replay = snapshot(active_record)
                stored_before_replay = store.get_campaign(campaign_id)
                expected = copy.deepcopy(response)
                expected["session_id"] = sid
                with patch.object(active, "resolve_species_trait_action",
                                  side_effect=AssertionError("Replay executed another long rest")), \
                     patch.object(events, "_occur",
                                  side_effect=AssertionError("Replay reapplied encounter effects")), \
                     patch.object(manager, "autosave_turn",
                                  side_effect=AssertionError("Replay saved another turn")):
                    replay = await http.post(f"/api/game/sessions/{sid}/species-actions", json=request)
                self.assertEqual(replay.status_code, 200, replay.text)
                self.assertEqual(replay.json(), expected)
                self.assertEqual(snapshot(active_record), before_replay)
                self.assertEqual(store.get_campaign(campaign_id), stored_before_replay)
                self.assertEqual(store.get_turn_action(campaign_id, request["action_id"]), receipt)
                self.assertEqual(manager.get_turn_action(active_record, request["action_id"]), receipt)
                assert_prior_receipt(manager, store, active_record)

    async def test_interrupted_long_rest_save_resume_and_receipt_preserve_hp_and_spells(self):
        session = self.manager.get(self.sid).game_session
        session.character.update(
            species="Human", race="Human", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19, cantrips=["Fire Bolt"],
            spells=["Magic Missile", "Shield"], **{"class": "Wizard"},
        )
        game.initialize_species_trait_state(session=session)
        spell_scope.initialize(session)
        session.world_state["spellcasting_v1"]["slots"]["1"] = 0
        session.world_state["spellcasting_v1"]["slot_turn"] = ["previous-combat", 1, 1]
        hp_before = session.character["current_hp"]
        spells_before = copy.deepcopy(session.world_state["spellcasting_v1"])
        event(session, "saved-rest-stop", 1200, 1800, behavior="INTERRUPTIVE",
              requires_decision=True, summary="A visitor needs a decision.",
              effects=[flag("rest_encounter")])
        campaign_id = self.created["campaign_id"]
        request = {"action": "long_rest", "action_id": str(uuid4())}

        def assert_interrupted(character, world):
            self.assertEqual(character["current_hp"], hp_before)
            self.assertLess(character["current_hp"], character["max_hp"])
            self.assertEqual(world["spellcasting_v1"], spells_before)
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], 1200)
            pending = events.pending_events(world)
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0]["event_id"], "saved-rest-stop")
            self.assertEqual(pending[0]["decision_status"], "PENDING")
            self.assertEqual(pending[0]["canonical_result"]["effects_applied"], 1)
            self.assertTrue(world["flags"]["scheduled:rest_encounter"])

        first = await self.http.post(
            f"/api/game/sessions/{self.sid}/species-actions", json=request,
        )
        self.assertEqual(first.status_code, 200, first.text)
        response = first.json()
        self.assertFalse(response["result"]["effects"]["rest_completed"])
        assert_interrupted(session.character, session.world_state)
        self.assertEqual(response["state"]["character"]["current_hp"], hp_before)
        self.assertEqual(response["state"]["spellcasting"]["slots"], {"1": 0})
        self.assertEqual(response["state"]["spellcasting"]["slot_turn"],
                         spells_before["slot_turn"])
        self.assertEqual(len(response["state"]["pending_event_decisions"]), 1)
        self.assertEqual(response["state"]["pending_event_decisions"][0]["summary"],
                         "A visitor needs a decision.")

        async def assert_replay(http, manager, sid):
            record = manager.get(sid)
            active = record.game_session
            before = copy.deepcopy(active.serialize_game_state())
            rng = active.rng.getstate()
            journal = copy.deepcopy(record.journal)
            stored = self.store.get_campaign(campaign_id)
            receipt = copy.deepcopy(manager.get_turn_action(record, request["action_id"]))
            self.assertEqual(receipt["response"], response)
            with patch.object(active, "resolve_species_trait_action",
                              side_effect=AssertionError("Replay executed another rest")), \
                 patch.object(manager, "autosave_turn",
                              side_effect=AssertionError("Replay saved another turn")):
                replay = await http.post(
                    f"/api/game/sessions/{sid}/species-actions", json=request,
                )
            self.assertEqual(replay.status_code, 200, replay.text)
            self.assertEqual(replay.json(), {**response, "session_id": sid})
            assert_interrupted(active.character, active.world_state)
            self.assertEqual(active.serialize_game_state(), before)
            self.assertEqual(active.rng.getstate(), rng)
            self.assertEqual(record.journal, journal)
            self.assertEqual(self.store.get_campaign(campaign_id), stored)
            self.assertEqual(manager.get_turn_action(record, request["action_id"]), receipt)

        # Check the autosave itself, then explicitly save through the public API.
        autosaved = self.store.get_campaign(campaign_id).payload["engine_save"]
        assert_interrupted(autosaved["player"], autosaved["world_state"])
        await assert_replay(self.http, self.manager, self.sid)
        saved = await self.http.post(f"/api/game/campaigns/{campaign_id}/save")
        self.assertEqual(saved.status_code, 200, saved.text)
        persisted = self.store.get_campaign(campaign_id).payload["engine_save"]
        assert_interrupted(persisted["player"], persisted["world_state"])

        # Fresh owners prevent the original in-memory session from hiding save loss.
        store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        manager = SessionManager(session_factory=scene, campaign_store=store)
        app = v1.create_app(session_manager=manager,
                            ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test") as http:
            resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            restored = manager.get(sid).game_session
            self.assertIsNot(restored, session)
            assert_interrupted(restored.character, restored.world_state)
            self.assertEqual(resumed.json()["state"]["character"]["current_hp"], hp_before)
            for key in ("spellcasting", "pending_event_decisions", "campaign_time"):
                self.assertEqual(resumed.json()["state"][key], response["state"][key])
            for key in ("spellcasting_v1", "scheduled_events", "campaign_time"):
                self.assertEqual(restored.world_state[key], persisted["world_state"][key])
            await assert_replay(http, manager, sid)

    async def test_old_interrupted_rest_replay_cannot_restore_resolved_encounter_after_resume(self):
        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(
            species="Orc", race="Orc", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19, cantrips=["Fire Bolt"],
            spells=["Magic Missile", "Shield"], **{"class": "Wizard"},
        )
        game.initialize_species_trait_state(session=session)
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        spell_scope.initialize(session)
        session.world_state["spellcasting_v1"]["slots"]["1"] = 0
        session.world_state["spellcasting_v1"]["slot_turn"] = ["previous-combat", 1, 1]
        traits = copy.deepcopy(session.character["species_trait_state"])
        spells = copy.deepcopy(session.world_state["spellcasting_v1"])
        event(session, "resolved-rest-stop", 1200, 1800, behavior="INTERRUPTIVE",
              requires_decision=True, summary="A visitor needs a decision.",
              effects=[flag("resolved_rest_encounter")])
        campaign_id = self.created["campaign_id"]
        stored_before_rest = self.store.get_campaign(campaign_id)
        rest_request = {"action": "long_rest", "action_id": str(uuid4())}
        interrupted = await self.http.post(
            f"/api/game/sessions/{self.sid}/species-actions", json=rest_request,
        )
        self.assertEqual(interrupted.status_code, 200, interrupted.text)
        rest_response = interrupted.json()
        self.assertFalse(rest_response["result"]["effects"]["rest_completed"])
        self.assertTrue(rest_response["result"]["effects"]["time_result"]["interrupted"])
        self.assertEqual(rest_response["result"]["effects"]["time_result"]["elapsed_seconds"], 1200)
        self.assertEqual(len(rest_response["state"]["pending_event_decisions"]), 1)
        self.assertEqual(events.pending_events(session.world_state)[0]["event_id"], "resolved-rest-stop")
        rest_receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, rest_request["action_id"]))
        self.assertEqual(rest_receipt["response"], rest_response)
        interrupted_save = self.store.get_campaign(campaign_id)
        self.assertEqual(len(interrupted_save.history), len(stored_before_rest.history) + 1)
        self.assertEqual(interrupted_save.payload["engine_save"], session.serialize_game_state())
        partial_clock = copy.deepcopy(session.world_state["campaign_time"])
        decision_request = {"message": "Konuşmayı seçiyorum.", "action_id": str(uuid4())}
        decision = await self.http.post(
            f"/api/game/sessions/{self.sid}/turn", json=decision_request,
        )
        self.assertEqual(decision.status_code, 200, decision.text)
        decision_response = decision.json()
        self.assertEqual(decision_response["state"]["pending_event_decisions"], [])

        def assert_resolved(character, world):
            self.assertEqual(character["current_hp"], 7)
            self.assertLess(character["current_hp"], character["max_hp"])
            self.assertEqual(character["species_trait_state"], traits)
            self.assertEqual(character["species_trait_state"]["adrenaline_rush_uses_remaining"], 0)
            self.assertEqual(world["spellcasting_v1"], spells)
            self.assertEqual(world["spellcasting_v1"]["slots"]["1"], 0)
            self.assertEqual(world["campaign_time"], partial_clock)
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], 1200)
            item = next(e for e in world["scheduled_events"] if e["event_id"] == "resolved-rest-stop")
            self.assertEqual(item["status"], "OCCURRED")
            self.assertEqual(item["decision_status"], "RESOLVED")
            self.assertEqual(item["player_decision"], "interact")
            self.assertEqual(item["canonical_result"]["effects_applied"], 1)
            self.assertTrue(world["flags"]["scheduled:resolved_rest_encounter"])
            self.assertEqual(events.pending_events(world), [])

        assert_resolved(session.character, session.world_state)
        committed = self.store.get_campaign(campaign_id)
        self.assertEqual(len(committed.history), len(interrupted_save.history) + 1)
        engine_save = copy.deepcopy(committed.payload["engine_save"])
        self.assertEqual(engine_save, session.serialize_game_state())
        assert_resolved(engine_save["player"], engine_save["world_state"])
        decision_receipt = copy.deepcopy(
            self.store.get_turn_action(campaign_id, decision_request["action_id"]),
        )
        self.assertEqual(decision_receipt["response"], decision_response)

        async def assert_old_rest_replay(http, manager, store, sid):
            active_record = manager.get(sid)
            active = active_record.game_session
            self.assertEqual(manager.get_turn_action(active_record, rest_request["action_id"]), rest_receipt)
            self.assertEqual(manager.get_turn_action(active_record, decision_request["action_id"]), decision_receipt)
            engine_before = copy.deepcopy(active.serialize_game_state())
            rng_before = active.rng.getstate()
            messages_before = copy.deepcopy(active.messages)
            journal_before = copy.deepcopy(active_record.journal)
            memory_before = copy.deepcopy(active_record.narrative_memory)
            receipts_before = copy.deepcopy(active_record.turn_action_receipts)
            # Resume may update metadata; replay itself must leave the store untouched.
            stored_before = store.get_campaign(campaign_id)
            with patch.object(active, "resolve_species_trait_action",
                              side_effect=AssertionError("Old receipt executed another rest")), \
                 patch.object(active, "run_player_turn",
                              side_effect=AssertionError("Old receipt resolved another encounter")), \
                 patch.object(manager, "autosave_turn",
                              side_effect=AssertionError("Old receipt saved another turn")):
                replay = await http.post(
                    f"/api/game/sessions/{sid}/species-actions", json=rest_request,
                )
            self.assertEqual(replay.status_code, 200, replay.text)
            # Historical response still says PENDING; canonical state must stay RESOLVED.
            self.assertEqual(replay.json(), {**rest_response, "session_id": sid})
            self.assertEqual(len(replay.json()["state"]["pending_event_decisions"]), 1)
            assert_resolved(active.character, active.world_state)
            self.assertEqual(serialize_session_state(active)["pending_event_decisions"], [])
            self.assertEqual(active.serialize_game_state(), engine_before)
            self.assertEqual(active.rng.getstate(), rng_before)
            self.assertEqual(active.messages, messages_before)
            self.assertEqual(active_record.journal, journal_before)
            self.assertEqual(active_record.narrative_memory, memory_before)
            self.assertEqual(active_record.turn_action_receipts, receipts_before)
            self.assertEqual(store.get_campaign(campaign_id), stored_before)
            self.assertEqual(store.get_campaign(campaign_id).history, committed.history)
            self.assertEqual(store.get_turn_action(campaign_id, rest_request["action_id"]), rest_receipt)
            self.assertEqual(store.get_turn_action(campaign_id, decision_request["action_id"]), decision_receipt)
            self.assertEqual(manager.get_turn_action(active_record, rest_request["action_id"]), rest_receipt)
            self.assertEqual(manager.get_turn_action(active_record, decision_request["action_id"]), decision_receipt)

        await assert_old_rest_replay(self.http, self.manager, self.store, self.sid)
        reopened_store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        manager = SessionManager(session_factory=scene, campaign_store=reopened_store)
        app = v1.create_app(session_manager=manager,
                            ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test") as http:
            resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            self.assertNotEqual(sid, self.sid)
            restored = manager.get(sid).game_session
            self.assertIsNot(restored, session)
            assert_resolved(restored.character, restored.world_state)
            self.assertEqual(restored.serialize_game_state(), engine_save)
            reopened = reopened_store.get_campaign(campaign_id)
            self.assertEqual(reopened.payload["engine_save"], engine_save)
            self.assertEqual(reopened.history, committed.history)
            for key in ("character", "spellcasting", "campaign_time", "pending_event_decisions"):
                self.assertEqual(resumed.json()["state"][key], decision_response["state"][key])
            await assert_old_rest_replay(http, manager, reopened_store, sid)

    async def test_old_interrupted_rest_replay_preserves_newer_recovery_after_resume(self):
        session = self.manager.get(self.sid).game_session
        session.character.update(
            species="Orc", race="Orc", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19, cantrips=["Fire Bolt"],
            spells=["Magic Missile", "Shield"], **{"class": "Wizard"},
        )
        game.initialize_species_trait_state(session=session)
        full_traits = copy.deepcopy(session.character["species_trait_state"])
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        session.character["species_trait_state"]["relentless_endurance_available"] = False
        depleted_traits = copy.deepcopy(session.character["species_trait_state"])
        spell_scope.initialize(session)
        full_slots = copy.deepcopy(session.world_state["spellcasting_v1"]["slots"])
        self.assertEqual(full_slots, {"1": 2})
        session.world_state["spellcasting_v1"]["slots"]["1"] = 0
        session.world_state["spellcasting_v1"]["slot_turn"] = ["previous-combat", 1, 1]
        depleted_spells = copy.deepcopy(session.world_state["spellcasting_v1"])
        event(session, "recovery-rest-stop", 1200, 1800, behavior="INTERRUPTIVE",
              requires_decision=True, summary="A visitor needs a decision.",
              effects=[flag("recovery_rest_encounter")])
        campaign_id = self.created["campaign_id"]
        stored_before = self.store.get_campaign(campaign_id)
        old_request = {"action": "long_rest", "action_id": str(uuid4())}
        interrupted = await self.http.post(
            f"/api/game/sessions/{self.sid}/species-actions", json=old_request,
        )
        self.assertEqual(interrupted.status_code, 200, interrupted.text)
        old_response = interrupted.json()
        self.assertFalse(old_response["result"]["effects"]["rest_completed"])
        self.assertTrue(old_response["result"]["effects"]["time_result"]["interrupted"])
        self.assertEqual(session.character["current_hp"], 7)
        self.assertEqual(session.character["species_trait_state"], depleted_traits)
        self.assertEqual(session.world_state["spellcasting_v1"], depleted_spells)
        self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], 1200)
        self.assertEqual(events.pending_events(session.world_state)[0]["event_id"], "recovery-rest-stop")
        interrupted_save = self.store.get_campaign(campaign_id)
        self.assertEqual(len(interrupted_save.history), len(stored_before.history) + 1)
        self.assertEqual(interrupted_save.payload["engine_save"], session.serialize_game_state())

        decision_request = {"message": "Konuşmayı seçiyorum.", "action_id": str(uuid4())}
        decision = await self.http.post(
            f"/api/game/sessions/{self.sid}/turn", json=decision_request,
        )
        self.assertEqual(decision.status_code, 200, decision.text)
        decision_response = decision.json()
        self.assertEqual(decision_response["state"]["pending_event_decisions"], [])
        self.assertEqual(session.character["current_hp"], 7)
        self.assertEqual(session.character["species_trait_state"], depleted_traits)
        self.assertEqual(session.world_state["spellcasting_v1"], depleted_spells)
        self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], 1200)
        resolved_event = copy.deepcopy(next(
            e for e in session.world_state["scheduled_events"]
            if e["event_id"] == "recovery-rest-stop"
        ))
        self.assertEqual(resolved_event["status"], "OCCURRED")
        self.assertEqual(resolved_event["decision_status"], "RESOLVED")
        self.assertEqual(resolved_event["player_decision"], "interact")
        self.assertEqual(resolved_event["canonical_result"]["effects_applied"], 1)
        decision_save = self.store.get_campaign(campaign_id)
        self.assertEqual(len(decision_save.history), len(interrupted_save.history) + 1)
        self.assertEqual(decision_save.payload["engine_save"], session.serialize_game_state())

        # Recovery must be earned by a distinct, actually completed API action.
        new_request = {"action": "long_rest", "action_id": str(uuid4())}
        self.assertEqual(len({old_request["action_id"], decision_request["action_id"],
                              new_request["action_id"]}), 3)
        completed = await self.http.post(
            f"/api/game/sessions/{self.sid}/species-actions", json=new_request,
        )
        self.assertEqual(completed.status_code, 200, completed.text)
        completed_response = completed.json()
        self.assertFalse(completed_response["result"]["effects"]["time_result"]["interrupted"])
        self.assertEqual(completed_response["result"]["effects"]["time_result"]["elapsed_seconds"], 8 * 3600)

        def assert_recovered(character, world):
            self.assertEqual(character["current_hp"], 19)
            self.assertEqual(character["current_hp"], character["max_hp"])
            self.assertGreater(character["current_hp"], old_response["state"]["character"]["current_hp"])
            self.assertEqual(character["species_trait_state"], full_traits)
            self.assertEqual(character["species_trait_state"]["adrenaline_rush_uses_remaining"], 2)
            self.assertTrue(character["species_trait_state"]["relentless_endurance_available"])
            self.assertNotEqual(character["species_trait_state"], depleted_traits)
            self.assertEqual(world["spellcasting_v1"]["slots"], full_slots)
            self.assertNotEqual(world["spellcasting_v1"]["slots"], depleted_spells["slots"])
            self.assertEqual(world["spellcasting_v1"]["slot_turn"], depleted_spells["slot_turn"])
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], 1200 + 8 * 3600)
            self.assertEqual(next(e for e in world["scheduled_events"]
                                  if e["event_id"] == "recovery-rest-stop"), resolved_event)
            self.assertTrue(world["flags"]["scheduled:recovery_rest_encounter"])
            self.assertEqual(events.pending_events(world), [])

        assert_recovered(session.character, session.world_state)
        committed = self.store.get_campaign(campaign_id)
        self.assertEqual(len(committed.history), len(decision_save.history) + 1)
        self.assertEqual(committed.history[:-1], decision_save.history)
        engine_save = copy.deepcopy(committed.payload["engine_save"])
        self.assertEqual(engine_save, session.serialize_game_state())
        assert_recovered(engine_save["player"], engine_save["world_state"])
        receipts = {}
        for request, response in ((old_request, old_response), (decision_request, decision_response),
                                  (new_request, completed_response)):
            receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, request["action_id"]))
            self.assertEqual(receipt["response"], response)
            receipts[request["action_id"]] = receipt

        async def assert_old_replay(http, manager, store, sid):
            record = manager.get(sid)
            active = record.game_session
            for action_id, receipt in receipts.items():
                self.assertEqual(manager.get_turn_action(record, action_id), receipt)
                self.assertEqual(store.get_turn_action(campaign_id, action_id), receipt)
            before = copy.deepcopy(active.serialize_game_state())
            rng = active.rng.getstate()
            messages = copy.deepcopy(active.messages)
            journal = copy.deepcopy(record.journal)
            memory = copy.deepcopy(record.narrative_memory)
            cached_receipts = copy.deepcopy(record.turn_action_receipts)
            # Resume can update metadata; compare replay with its own store snapshot.
            stored = store.get_campaign(campaign_id)
            with patch.object(active, "resolve_species_trait_action",
                              side_effect=AssertionError("Old receipt executed another rest")), \
                 patch.object(active, "run_player_turn",
                              side_effect=AssertionError("Old receipt resolved another encounter")), \
                 patch.object(manager, "autosave_turn",
                              side_effect=AssertionError("Old receipt saved another turn")):
                replay = await http.post(
                    f"/api/game/sessions/{sid}/species-actions", json=old_request,
                )
            self.assertEqual(replay.status_code, 200, replay.text)
            self.assertEqual(replay.json(), {**old_response, "session_id": sid})
            # Historical depleted/PENDING output is not the current canonical state.
            self.assertEqual(replay.json()["state"]["character"]["current_hp"], 7)
            self.assertEqual(replay.json()["state"]["spellcasting"]["slots"], {"1": 0})
            self.assertEqual(len(replay.json()["state"]["pending_event_decisions"]), 1)
            assert_recovered(active.character, active.world_state)
            for key in ("character", "spellcasting", "campaign_time", "pending_event_decisions"):
                self.assertEqual(serialize_session_state(active)[key], completed_response["state"][key])
            self.assertEqual(active.serialize_game_state(), before)
            self.assertEqual(active.rng.getstate(), rng)
            self.assertEqual(active.messages, messages)
            self.assertEqual(record.journal, journal)
            self.assertEqual(record.narrative_memory, memory)
            self.assertEqual(record.turn_action_receipts, cached_receipts)
            after = store.get_campaign(campaign_id)
            self.assertEqual(after, stored)
            self.assertEqual(after.history, committed.history)
            self.assertEqual(after.payload["engine_save"], engine_save)
            assert_recovered(after.payload["engine_save"]["player"], after.payload["engine_save"]["world_state"])
            for action_id, receipt in receipts.items():
                self.assertEqual(store.get_turn_action(campaign_id, action_id), receipt)
                self.assertEqual(manager.get_turn_action(record, action_id), receipt)

        await assert_old_replay(self.http, self.manager, self.store, self.sid)
        reopened_store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        manager = SessionManager(session_factory=scene, campaign_store=reopened_store)
        app = v1.create_app(session_manager=manager,
                            ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test") as http:
            resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            self.assertNotEqual(sid, self.sid)
            restored = manager.get(sid).game_session
            self.assertIsNot(restored, session)
            self.assertEqual(restored.serialize_game_state(), engine_save)
            assert_recovered(restored.character, restored.world_state)
            self.assertEqual(reopened_store.get_campaign(campaign_id).history, committed.history)
            for key in ("character", "spellcasting", "campaign_time", "pending_event_decisions"):
                self.assertEqual(resumed.json()["state"][key], completed_response["state"][key])
            await assert_old_replay(http, manager, reopened_store, sid)

    async def test_old_completed_orc_short_rest_replay_preserves_later_spent_rush_after_resume(self):
        from api.tests.test_death_system import start_test_combat

        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(
            species="Orc", race="Orc", level=1, proficiency_bonus=2,
            current_hp=19, max_hp=19, armor_class=1, speed_ft=30,
        )
        game.initialize_species_trait_state(session=session)
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        campaign_id = self.created["campaign_id"]
        stored_before = self.store.get_campaign(campaign_id)
        elapsed_before = session.world_state["campaign_time"]["elapsed_seconds"]
        rest_request = {"action": "short_rest", "action_id": str(uuid4())}
        rested = await self.http.post(
            f"/api/game/sessions/{self.sid}/species-actions", json=rest_request,
        )
        self.assertEqual(rested.status_code, 200, rested.text)
        rest_response = rested.json()
        self.assertEqual(rest_response["result"]["action"], "short_rest")
        effects = rest_response["result"]["effects"]
        self.assertEqual(effects["adrenaline_rush_uses_refreshed"], 2)
        self.assertFalse(effects["time_result"]["interrupted"])
        self.assertEqual(effects["time_result"]["elapsed_seconds"], 3600)
        self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], elapsed_before + 3600)
        rested_traits = copy.deepcopy(session.character["species_trait_state"])
        self.assertEqual(rested_traits["adrenaline_rush_uses_remaining"], 2)
        rest_time = copy.deepcopy(session.world_state["campaign_time"])
        rest_save = self.store.get_campaign(campaign_id)
        self.assertEqual(len(rest_save.history), len(stored_before.history) + 1)
        self.assertEqual(rest_save.payload["engine_save"], session.serialize_game_state())

        # Establish combat only; spend recovered uses and advance time through
        # distinct accepted API actions, so the newer state is durably earned.
        start_test_combat(session)
        enemy = session.world_state["npcs"][-1]
        session.world_state["attack_environment"] = {"pairs": {
            enemy["id"] + "|player": {
                "distance_ft": 5, "attacker_sees_target": True,
                "target_sees_attacker": True, "cover": "none",
            },
        }}
        later_requests = [
            {"message": "Use the selected species ability.", "action_id": str(uuid4()),
             "combat_action": {"steps": [
                 {"kind": "species", "ability": "adrenaline_rush"},
             ]}},
            {"message": "End this combat turn.", "action_id": str(uuid4()),
             "combat_action": {"steps": [{"kind": "end_turn"}]}},
        ]
        self.assertEqual(len({rest_request["action_id"],
                              *(r["action_id"] for r in later_requests)}), 3)
        responses = [(rest_request, rest_response)]
        previous = rest_save
        for request in later_requests:
            with patch("game.roll_d20", return_value=15), \
                 patch("game.roll_damage", return_value=4):
                accepted = await self.http.post(
                    f"/api/game/sessions/{self.sid}/turn", json=request,
                )
            self.assertEqual(accepted.status_code, 200, accepted.text)
            responses.append((request, accepted.json()))
            saved = self.store.get_campaign(campaign_id)
            self.assertEqual(len(saved.history), len(previous.history) + 1)
            self.assertEqual(saved.history[:-1], previous.history)
            self.assertEqual(saved.payload["engine_save"], session.serialize_game_state())
            previous = saved
        rush_traits = responses[1][1]["state"]["character"]["species_trait_state"]
        self.assertEqual(rush_traits["adrenaline_rush_uses_remaining"], 1)
        self.assertEqual(rush_traits["temporary_hit_points"], 2)
        self.assertEqual(rush_traits["movement_budget_ft"], 60)
        self.assertEqual(rush_traits["movement_effect"], {"kind": "dash", "distance_ft": 60})

        def assert_spent(character, world):
            traits = character["species_trait_state"]
            self.assertEqual(traits["adrenaline_rush_uses_remaining"], 1)
            self.assertEqual(traits["temporary_hit_points"], 0)
            self.assertEqual(traits["movement_budget_ft"], 0)
            self.assertIsNone(traits["movement_effect"])
            self.assertNotEqual(traits, rested_traits)
            self.assertEqual(character["current_hp"], 17)  # 4 damage after 2 temporary HP.
            self.assertEqual(world["campaign_time"]["elapsed_seconds"],
                             rest_time["elapsed_seconds"] + 6)
            self.assertTrue(world["combat"]["active"])
            self.assertEqual(world["combat"]["current_actor_id"], "player")

        assert_spent(session.character, session.world_state)
        committed = self.store.get_campaign(campaign_id)
        engine_save = copy.deepcopy(committed.payload["engine_save"])
        self.assertEqual(engine_save, session.serialize_game_state())
        assert_spent(engine_save["player"], engine_save["world_state"])
        receipts = {}
        for request, response in responses:
            receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, request["action_id"]))
            self.assertEqual(receipt["response"], response)
            receipts[request["action_id"]] = receipt

        async def assert_historical_replay(http, manager, store, sid):
            active_record = manager.get(sid)
            active = active_record.game_session
            before = copy.deepcopy(active.serialize_game_state())
            rng = active.rng.getstate()
            messages = copy.deepcopy(active.messages)
            journal = copy.deepcopy(active_record.journal)
            memory = copy.deepcopy(active_record.narrative_memory)
            cached_receipts = copy.deepcopy(active_record.turn_action_receipts)
            for action_id, receipt in receipts.items():
                self.assertEqual(manager.get_turn_action(active_record, action_id), receipt)
                self.assertEqual(store.get_turn_action(campaign_id, action_id), receipt)
            # Resume may update metadata; only replay must leave this unchanged.
            stored = store.get_campaign(campaign_id)
            with patch.object(active, "resolve_species_trait_action",
                              side_effect=AssertionError("Historical receipt executed another short rest")), \
                 patch.object(active, "run_player_turn",
                              side_effect=AssertionError("Historical receipt executed another turn")), \
                 patch.object(manager, "autosave_turn",
                              side_effect=AssertionError("Historical receipt saved another turn")):
                replay = await http.post(
                    f"/api/game/sessions/{sid}/species-actions", json=rest_request,
                )
            self.assertEqual(replay.status_code, 200, replay.text)
            self.assertEqual(replay.json(), {**rest_response, "session_id": sid})
            self.assertEqual(replay.json()["result"]["effects"]["adrenaline_rush_uses_refreshed"], 2)
            self.assertEqual(replay.json()["state"]["character"]["species_trait_state"], rested_traits)
            assert_spent(active.character, active.world_state)
            for key in ("character", "campaign_time", "combat"):
                self.assertEqual(serialize_session_state(active)[key], responses[-1][1]["state"][key])
            self.assertEqual(active.serialize_game_state(), before)
            self.assertEqual(active.rng.getstate(), rng)
            self.assertEqual(active.messages, messages)
            self.assertEqual(active_record.journal, journal)
            self.assertEqual(active_record.narrative_memory, memory)
            self.assertEqual(active_record.turn_action_receipts, cached_receipts)
            after = store.get_campaign(campaign_id)
            self.assertEqual(after, stored)
            self.assertEqual(after.history, committed.history)
            self.assertEqual(after.payload["engine_save"], engine_save)
            assert_spent(after.payload["engine_save"]["player"], after.payload["engine_save"]["world_state"])
            for action_id, receipt in receipts.items():
                self.assertEqual(store.get_turn_action(campaign_id, action_id), receipt)
                self.assertEqual(manager.get_turn_action(active_record, action_id), receipt)

        await assert_historical_replay(self.http, self.manager, self.store, self.sid)
        reopened_store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        manager = SessionManager(session_factory=scene, campaign_store=reopened_store)
        app = v1.create_app(session_manager=manager,
                            ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test") as http:
            resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            self.assertNotEqual(sid, self.sid)
            restored = manager.get(sid).game_session
            self.assertIsNot(restored, session)
            self.assertEqual(restored.serialize_game_state(), engine_save)
            assert_spent(restored.character, restored.world_state)
            self.assertEqual(reopened_store.get_campaign(campaign_id).history, committed.history)
            for key in ("character", "campaign_time", "combat"):
                self.assertEqual(resumed.json()["state"][key], responses[-1][1]["state"][key])
            await assert_historical_replay(http, manager, reopened_store, sid)

    async def test_old_completed_rest_replay_preserves_later_damage_and_spent_resources_after_resume(self):
        from api.tests.test_death_system import start_test_combat

        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(
            species="Orc", race="Orc", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19, armor_class=1, charisma=16,
            cantrips=["Fire Bolt"], spells=["Magic Missile", "Shield"],
            **{"class": "Sorcerer"},
        )
        game.initialize_species_trait_state(session=session)
        full_traits = copy.deepcopy(session.character["species_trait_state"])
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        session.character["species_trait_state"]["relentless_endurance_available"] = False
        spell_scope.initialize(session)
        session.world_state["spellcasting_v1"]["slots"]["1"] = 0
        campaign_id = self.created["campaign_id"]
        stored_before = self.store.get_campaign(campaign_id)
        rest_request = {"action": "long_rest", "action_id": str(uuid4())}
        rested = await self.http.post(
            f"/api/game/sessions/{self.sid}/species-actions", json=rest_request,
        )
        self.assertEqual(rested.status_code, 200, rested.text)
        rest_response = rested.json()
        self.assertFalse(rest_response["result"]["effects"]["time_result"]["interrupted"])
        self.assertEqual(rest_response["result"]["effects"]["time_result"]["elapsed_seconds"], 8 * 3600)
        self.assertEqual(session.character["current_hp"], 19)
        self.assertEqual(session.character["species_trait_state"], full_traits)
        self.assertEqual(session.world_state["spellcasting_v1"]["slots"], {"1": 2})
        rest_time = copy.deepcopy(session.world_state["campaign_time"])
        rest_save = self.store.get_campaign(campaign_id)
        self.assertEqual(len(rest_save.history), len(stored_before.history) + 1)
        self.assertEqual(rest_save.payload["engine_save"], session.serialize_game_state())

        # Only establish a combat fixture here. Later damage and expenditure must
        # be earned and committed by distinct API actions, not dictionary edits.
        start_test_combat(session)
        enemy = session.world_state["npcs"][-1]
        enemy.update(current_hp=100, max_hp=100)
        session.world_state["equipment"] = {"main_hand": None, "off_hand": None}
        session.world_state["attack_environment"] = {"pairs": {
            "player|" + enemy["id"]: {
                "distance_ft": 5, "attacker_sees_target": True,
                "target_sees_attacker": True, "cover": "none",
            },
            enemy["id"] + "|player": {
                "distance_ft": 5, "attacker_sees_target": True,
                "target_sees_attacker": True, "cover": "none",
            },
        }}
        later_requests = [
            {"message": "Resolve the selected spell.", "action_id": str(uuid4()),
             "combat_action": {"steps": [
                 {"kind": "magic", "ability": "Magic Missile", "target_id": enemy["id"]},
             ]}},
            {"message": "Use the selected species ability.", "action_id": str(uuid4()),
             "combat_action": {"steps": [
                 {"kind": "species", "ability": "adrenaline_rush"},
             ]}},
            {"message": "End this combat turn.", "action_id": str(uuid4()),
             "combat_action": {"steps": [{"kind": "end_turn"}]}},
        ]
        self.assertEqual(len({rest_request["action_id"],
                              *(r["action_id"] for r in later_requests)}), 4)
        responses = [(rest_request, rest_response)]
        previous = rest_save
        for request in later_requests:
            with patch("game.roll_d20", return_value=15), \
                 patch("game.roll_damage", return_value=4):
                accepted = await self.http.post(
                    f"/api/game/sessions/{self.sid}/turn", json=request,
                )
            self.assertEqual(accepted.status_code, 200, accepted.text)
            responses.append((request, accepted.json()))
            saved = self.store.get_campaign(campaign_id)
            self.assertEqual(len(saved.history), len(previous.history) + 1)
            self.assertEqual(saved.history[:-1], previous.history)
            self.assertEqual(saved.payload["engine_save"], session.serialize_game_state())
            previous = saved
        self.assertEqual(responses[1][1]["state"]["spellcasting"]["slots"], {"1": 1})
        self.assertEqual(responses[2][1]["state"]["character"]["species_trait_state"]
                         ["adrenaline_rush_uses_remaining"], 1)
        self.assertEqual(responses[2][1]["state"]["character"]["current_hp"], 19)

        def assert_spent(character, world):
            self.assertEqual(character["current_hp"], 17)  # 4 damage, after 2 temporary HP.
            self.assertLess(character["current_hp"], rest_response["state"]["character"]["current_hp"])
            self.assertEqual(character["species_trait_state"]["adrenaline_rush_uses_remaining"], 1)
            self.assertEqual(character["species_trait_state"]["temporary_hit_points"], 0)
            self.assertNotEqual(character["species_trait_state"], full_traits)
            self.assertEqual(world["spellcasting_v1"]["slots"], {"1": 1})
            self.assertIsNotNone(world["spellcasting_v1"]["slot_turn"])
            self.assertEqual(world["campaign_time"]["elapsed_seconds"],
                             rest_time["elapsed_seconds"] + 6)

        assert_spent(session.character, session.world_state)
        committed = self.store.get_campaign(campaign_id)
        engine_save = copy.deepcopy(committed.payload["engine_save"])
        self.assertEqual(engine_save, session.serialize_game_state())
        assert_spent(engine_save["player"], engine_save["world_state"])
        receipts = {}
        for request, response in responses:
            receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, request["action_id"]))
            self.assertEqual(receipt["response"], response)
            receipts[request["action_id"]] = receipt

        async def assert_historical_replay(http, manager, store, sid):
            active_record = manager.get(sid)
            active = active_record.game_session
            for action_id, receipt in receipts.items():
                self.assertEqual(manager.get_turn_action(active_record, action_id), receipt)
                self.assertEqual(store.get_turn_action(campaign_id, action_id), receipt)
            before = copy.deepcopy(active.serialize_game_state())
            rng = active.rng.getstate()
            messages = copy.deepcopy(active.messages)
            journal = copy.deepcopy(active_record.journal)
            memory = copy.deepcopy(active_record.narrative_memory)
            cached_receipts = copy.deepcopy(active_record.turn_action_receipts)
            # Resume may update metadata; measure replay against its own snapshot.
            stored = store.get_campaign(campaign_id)
            with patch.object(active, "resolve_species_trait_action",
                              side_effect=AssertionError("Historical receipt executed another rest")), \
                 patch.object(active, "run_player_turn",
                              side_effect=AssertionError("Historical receipt executed another turn")), \
                 patch.object(manager, "autosave_turn",
                              side_effect=AssertionError("Historical receipt saved another turn")):
                replay = await http.post(
                    f"/api/game/sessions/{sid}/species-actions", json=rest_request,
                )
            self.assertEqual(replay.status_code, 200, replay.text)
            self.assertEqual(replay.json(), {**rest_response, "session_id": sid})
            # The recovered response is historical, not the latest canonical state.
            self.assertEqual(replay.json()["state"]["character"]["current_hp"], 19)
            self.assertEqual(replay.json()["state"]["character"]["species_trait_state"], full_traits)
            self.assertEqual(replay.json()["state"]["spellcasting"]["slots"], {"1": 2})
            assert_spent(active.character, active.world_state)
            for key in ("character", "spellcasting", "campaign_time", "combat"):
                self.assertEqual(serialize_session_state(active)[key], responses[-1][1]["state"][key])
            self.assertEqual(active.serialize_game_state(), before)
            self.assertEqual(active.rng.getstate(), rng)
            self.assertEqual(active.messages, messages)
            self.assertEqual(active_record.journal, journal)
            self.assertEqual(active_record.narrative_memory, memory)
            self.assertEqual(active_record.turn_action_receipts, cached_receipts)
            after = store.get_campaign(campaign_id)
            self.assertEqual(after, stored)
            self.assertEqual(after.history, committed.history)
            self.assertEqual(after.payload["engine_save"], engine_save)
            assert_spent(after.payload["engine_save"]["player"], after.payload["engine_save"]["world_state"])
            for action_id, receipt in receipts.items():
                self.assertEqual(store.get_turn_action(campaign_id, action_id), receipt)
                self.assertEqual(manager.get_turn_action(active_record, action_id), receipt)

        await assert_historical_replay(self.http, self.manager, self.store, self.sid)
        reopened_store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        manager = SessionManager(session_factory=scene, campaign_store=reopened_store)
        app = v1.create_app(session_manager=manager,
                            ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test") as http:
            resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            self.assertNotEqual(sid, self.sid)
            restored = manager.get(sid).game_session
            self.assertIsNot(restored, session)
            self.assertEqual(restored.serialize_game_state(), engine_save)
            assert_spent(restored.character, restored.world_state)
            self.assertEqual(reopened_store.get_campaign(campaign_id).history, committed.history)
            for key in ("character", "spellcasting", "campaign_time", "combat"):
                self.assertEqual(resumed.json()["state"][key], responses[-1][1]["state"][key])
            await assert_historical_replay(http, manager, reopened_store, sid)

    @expects_error_logs({"Campaign autosave failed": 1})
    async def test_interrupted_rest_decision_failed_save_restores_pending_then_retries_and_replays(self):
        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(
            species="Orc", race="Orc", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19, cantrips=["Fire Bolt"],
            spells=["Magic Missile", "Shield"], **{"class": "Wizard"},
        )
        game.initialize_species_trait_state(session=session)
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        spell_scope.initialize(session)
        session.world_state["spellcasting_v1"]["slots"]["1"] = 0
        session.world_state["spellcasting_v1"]["slot_turn"] = ["previous-combat", 1, 1]
        traits = copy.deepcopy(session.character["species_trait_state"])
        spells = copy.deepcopy(session.world_state["spellcasting_v1"])
        event(session, "rest-decision-stop", 1200, 1800, behavior="INTERRUPTIVE",
              requires_decision=True, summary="A visitor needs a decision.",
              effects=[flag("rest_decision_encounter")])
        campaign_id = self.created["campaign_id"]
        rest_request = {"action": "long_rest", "action_id": str(uuid4())}
        interrupted = await self.http.post(
            f"/api/game/sessions/{self.sid}/species-actions", json=rest_request,
        )
        self.assertEqual(interrupted.status_code, 200, interrupted.text)
        rest_response = interrupted.json()
        self.assertFalse(rest_response["result"]["effects"]["rest_completed"])
        self.assertTrue(rest_response["result"]["effects"]["time_result"]["interrupted"])
        self.assertEqual(rest_response["result"]["effects"]["time_result"]["elapsed_seconds"], 1200)
        rest_receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, rest_request["action_id"]))
        self.assertEqual(rest_receipt["response"], rest_response)
        partial_clock = copy.deepcopy(session.world_state["campaign_time"])

        def assert_rest_unfinished(character, world, decision_status):
            self.assertEqual(character["current_hp"], 7)
            self.assertLess(character["current_hp"], character["max_hp"])
            self.assertEqual(character["species_trait_state"], traits)
            self.assertEqual(character["species_trait_state"]["adrenaline_rush_uses_remaining"], 0)
            self.assertEqual(world["spellcasting_v1"], spells)
            self.assertEqual(world["spellcasting_v1"]["slots"]["1"], 0)
            self.assertEqual(world["campaign_time"], partial_clock)
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], 1200)
            item = next(e for e in world["scheduled_events"] if e["event_id"] == "rest-decision-stop")
            self.assertEqual(item["status"], "OCCURRED")
            self.assertEqual(item["decision_status"], decision_status)
            self.assertEqual(item["player_decision"], "" if decision_status == "PENDING" else "interact")
            self.assertEqual(item["canonical_result"]["effects_applied"], 1)
            self.assertTrue(world["flags"]["scheduled:rest_decision_encounter"])
            self.assertEqual([e["event_id"] for e in events.pending_events(world)],
                             ["rest-decision-stop"] if decision_status == "PENDING" else [])

        assert_rest_unfinished(session.character, session.world_state, "PENDING")
        before = copy.deepcopy(session.serialize_game_state())
        rng = session.rng.getstate()
        messages = copy.deepcopy(session.messages)
        journal = copy.deepcopy(record.journal)
        memory = copy.deepcopy(record.narrative_memory)
        receipts = copy.deepcopy(record.turn_action_receipts)
        stored = self.store.get_campaign(campaign_id)
        self.assertEqual(stored.payload["engine_save"], before)
        request = {"message": "Konuşmayı seçiyorum.", "action_id": str(uuid4())}
        path = f"/api/game/sessions/{self.sid}/turn"

        def reject_decision(*args, **kwargs):
            # Fail after the pending encounter has actually been resolved.
            assert_rest_unfinished(session.character, session.world_state, "RESOLVED")
            receipt = kwargs["turn_action_receipt"]
            self.assertEqual(receipt["action_id"], request["action_id"])
            self.assertEqual(receipt["response"]["state"]["pending_event_decisions"], [])
            raise CampaignStorageError("test interrupted rest decision autosave failure")

        with patch.object(self.store, "save_campaign", side_effect=reject_decision) as save:
            failed = await self.http.post(path, json=request)
        self.assertEqual(save.call_count, 1)
        self.assertEqual(failed.status_code, 503, failed.text)
        assert_rest_unfinished(session.character, session.world_state, "PENDING")
        self.assertEqual(session.serialize_game_state(), before)
        self.assertEqual(session.rng.getstate(), rng)
        self.assertEqual(session.messages, messages)
        self.assertEqual(record.journal, journal)
        self.assertEqual(record.narrative_memory, memory)
        self.assertEqual(record.turn_action_receipts, receipts)
        self.assertEqual(self.store.get_campaign(campaign_id), stored)
        self.assertIsNone(self.manager.get_turn_action(record, request["action_id"]))
        self.assertIsNone(self.store.get_turn_action(campaign_id, request["action_id"]))
        self.assertNotIn(request["action_id"], record.turn_action_receipts)

        with patch.object(self.store, "save_campaign", wraps=self.store.save_campaign) as save:
            retried = await self.http.post(path, json=request)
        self.assertEqual(save.call_count, 1)
        self.assertEqual(retried.status_code, 200, retried.text)
        response = retried.json()
        self.assertEqual(response["state"]["pending_event_decisions"], [])
        assert_rest_unfinished(session.character, session.world_state, "RESOLVED")
        committed = self.store.get_campaign(campaign_id)
        self.assertEqual(len(committed.history), len(stored.history) + 1)
        engine_save = committed.payload["engine_save"]
        self.assertEqual(engine_save, session.serialize_game_state())
        assert_rest_unfinished(engine_save["player"], engine_save["world_state"], "RESOLVED")
        receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, request["action_id"]))
        self.assertEqual(receipt["response"], response)

        async def assert_replay(http, manager, store, sid):
            active_record = manager.get(sid)
            active = active_record.game_session
            engine_before = copy.deepcopy(active.serialize_game_state())
            rng_before = active.rng.getstate()
            messages_before = copy.deepcopy(active.messages)
            journal_before = copy.deepcopy(active_record.journal)
            memory_before = copy.deepcopy(active_record.narrative_memory)
            receipts_before = copy.deepcopy(active_record.turn_action_receipts)
            stored_before = store.get_campaign(campaign_id)
            with patch.object(active, "run_player_turn",
                              side_effect=AssertionError("Replay resolved another decision")), \
                 patch.object(active, "resolve_species_trait_action",
                              side_effect=AssertionError("Replay completed the interrupted rest")), \
                 patch.object(manager, "autosave_turn",
                              side_effect=AssertionError("Replay saved another turn")):
                replay = await http.post(f"/api/game/sessions/{sid}/turn", json=request)
            self.assertEqual(replay.status_code, 200, replay.text)
            self.assertEqual(replay.json(), {**response, "session_id": sid})
            assert_rest_unfinished(active.character, active.world_state, "RESOLVED")
            self.assertEqual(active.serialize_game_state(), engine_before)
            self.assertEqual(active.rng.getstate(), rng_before)
            self.assertEqual(active.messages, messages_before)
            self.assertEqual(active_record.journal, journal_before)
            self.assertEqual(active_record.narrative_memory, memory_before)
            self.assertEqual(active_record.turn_action_receipts, receipts_before)
            self.assertEqual(store.get_campaign(campaign_id), stored_before)
            self.assertEqual(store.get_turn_action(campaign_id, request["action_id"]), receipt)
            self.assertEqual(manager.get_turn_action(active_record, request["action_id"]), receipt)
            self.assertEqual(store.get_turn_action(campaign_id, rest_request["action_id"]), rest_receipt)

        await assert_replay(self.http, self.manager, self.store, self.sid)
        reopened_store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        manager = SessionManager(session_factory=scene, campaign_store=reopened_store)
        app = v1.create_app(session_manager=manager,
                            ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test") as http:
            resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            restored_record = manager.get(sid)
            restored = restored_record.game_session
            self.assertIsNot(restored, session)
            assert_rest_unfinished(restored.character, restored.world_state, "RESOLVED")
            self.assertEqual(restored.serialize_game_state(), engine_save)
            self.assertEqual(restored_record.journal, record.journal)
            reopened = reopened_store.get_campaign(campaign_id)
            self.assertEqual(reopened.payload["engine_save"], engine_save)
            self.assertEqual(reopened.history, committed.history)
            self.assertEqual(manager.get_turn_action(restored_record, request["action_id"]), receipt)
            for key in ("character", "spellcasting", "campaign_time", "pending_event_decisions"):
                self.assertEqual(resumed.json()["state"][key], response["state"][key])
            await assert_replay(http, manager, reopened_store, sid)

    @expects_error_logs({"Campaign autosave failed": 1})
    async def test_interrupted_rest_combat_failed_save_restores_pending_then_reopens_retries_and_replays(self):
        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(
            species="Orc", race="Orc", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19, cantrips=["Fire Bolt"],
            spells=["Magic Missile", "Shield"], **{"class": "Wizard"},
        )
        game.initialize_species_trait_state(session=session)
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        spell_scope.initialize(session)
        session.world_state["spellcasting_v1"]["slots"]["1"] = 0
        session.world_state["spellcasting_v1"]["slot_turn"] = ["previous-combat", 1, 1]
        traits = copy.deepcopy(session.character["species_trait_state"])
        spells = copy.deepcopy(session.world_state["spellcasting_v1"])
        npc = session.create_npc_from_ai({"name": "Rakip", "role": "Muhafız", "location": "tavern"})
        event(session, "rest-combat-stop", 1200, 1800, behavior="INTERRUPTIVE",
              requires_decision=True, combat_npc_id=npc["id"],
              summary="A rival interrupts the rest.", effects=[flag("rest_combat_encounter")])
        campaign_id = self.created["campaign_id"]
        rest_request = {"action": "long_rest", "action_id": str(uuid4())}
        interrupted = await self.http.post(
            f"/api/game/sessions/{self.sid}/species-actions", json=rest_request,
        )
        self.assertEqual(interrupted.status_code, 200, interrupted.text)
        rest_response = interrupted.json()
        effects = rest_response["result"]["effects"]
        self.assertFalse(effects["rest_completed"])
        self.assertTrue(effects["time_result"]["interrupted"])
        self.assertEqual(effects["time_result"]["elapsed_seconds"], 1200)
        self.assertEqual(effects["time_result"]["remaining_seconds"], 8 * 3600 - 1200)
        self.assertTrue(rest_response["state"]["pending_event_decisions"][0]["can_fight"])
        rest_receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, rest_request["action_id"]))
        self.assertEqual(rest_receipt["response"], rest_response)
        partial_clock = copy.deepcopy(session.world_state["campaign_time"])

        def assert_rest_unfinished(character, world, status):
            self.assertEqual(character["current_hp"], 7)
            self.assertLess(character["current_hp"], character["max_hp"])
            self.assertEqual(character["species_trait_state"], traits)
            self.assertEqual(character["species_trait_state"]["adrenaline_rush_uses_remaining"], 0)
            self.assertEqual(world["spellcasting_v1"], spells)
            self.assertEqual(world["spellcasting_v1"]["slots"]["1"], 0)
            self.assertEqual(world["campaign_time"], partial_clock)
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], 1200)
            pending = events.pending_events(world)
            self.assertEqual(len(pending), 1)
            item = pending[0]
            self.assertEqual(item["event_id"], "rest-combat-stop")
            self.assertEqual(item["status"], "OCCURRED")
            self.assertEqual(item["decision_status"], status)
            self.assertEqual(item["player_decision"], "")
            self.assertEqual(item["combat_npc_id"], npc["id"])
            self.assertEqual(item["canonical_result"]["effects_applied"], 1)
            self.assertTrue(world["flags"]["scheduled:rest_combat_encounter"])
            combat = world["combat"]
            self.assertEqual(combat["active"], status == "IN_COMBAT")
            if status == "IN_COMBAT":
                self.assertEqual(combat["target_id"], npc["id"])
                self.assertEqual(combat["participants"].count(npc["id"]), 1)
                self.assertEqual(combat["round"], 1)
            self.assertEqual(events.public_pending(world)[0]["in_combat"], status == "IN_COMBAT")

        assert_rest_unfinished(session.character, session.world_state, "PENDING")
        before = copy.deepcopy(session.serialize_game_state())
        rng = session.rng.getstate()
        messages = copy.deepcopy(session.messages)
        journal = copy.deepcopy(record.journal)
        memory = copy.deepcopy(record.narrative_memory)
        receipts = copy.deepcopy(record.turn_action_receipts)
        stored = self.store.get_campaign(campaign_id)
        self.assertEqual(stored.payload["engine_save"], before)
        request = {"message": "Savaşmayı seçiyorum.", "action_id": str(uuid4())}

        def reject_combat(*args, **kwargs):
            # Fail only once the canonical NPC handoff and decision effects exist.
            assert_rest_unfinished(session.character, session.world_state, "IN_COMBAT")
            receipt = kwargs["turn_action_receipt"]
            self.assertEqual(receipt["action_id"], request["action_id"])
            self.assertTrue(receipt["response"]["state"]["combat"]["active"])
            self.assertTrue(receipt["response"]["state"]["pending_event_decisions"][0]["in_combat"])
            raise CampaignStorageError("test interrupted rest combat autosave failure")

        with patch.object(session, "start_combat", wraps=session.start_combat) as start, \
             patch.object(self.store, "save_campaign", side_effect=reject_combat) as save:
            failed = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=request)
        self.assertEqual(start.call_count, 1)
        self.assertEqual(save.call_count, 1)
        self.assertEqual(failed.status_code, 503, failed.text)
        assert_rest_unfinished(session.character, session.world_state, "PENDING")
        self.assertEqual(session.serialize_game_state(), before)
        self.assertEqual(session.rng.getstate(), rng)
        self.assertEqual(session.messages, messages)
        self.assertEqual(record.journal, journal)
        self.assertEqual(record.narrative_memory, memory)
        self.assertEqual(record.turn_action_receipts, receipts)
        self.assertEqual(self.store.get_campaign(campaign_id), stored)
        self.assertIsNone(self.manager.get_turn_action(record, request["action_id"]))
        self.assertIsNone(self.store.get_turn_action(campaign_id, request["action_id"]))
        self.assertNotIn(request["action_id"], record.turn_action_receipts)

        async def assert_replay(http, manager, store, sid):
            active_record = manager.get(sid)
            active = active_record.game_session
            engine_before = copy.deepcopy(active.serialize_game_state())
            rng_before = active.rng.getstate()
            messages_before = copy.deepcopy(active.messages)
            journal_before = copy.deepcopy(active_record.journal)
            memory_before = copy.deepcopy(active_record.narrative_memory)
            receipts_before = copy.deepcopy(active_record.turn_action_receipts)
            stored_before = store.get_campaign(campaign_id)
            with patch.object(active, "run_player_turn",
                              side_effect=AssertionError("Replay executed another turn")), \
                 patch.object(active, "start_combat",
                              side_effect=AssertionError("Replay started combat again")), \
                 patch.object(active, "resolve_species_trait_action",
                              side_effect=AssertionError("Replay completed the interrupted rest")), \
                 patch.object(manager, "autosave_turn",
                              side_effect=AssertionError("Replay saved another turn")):
                replay = await http.post(f"/api/game/sessions/{sid}/turn", json=request)
            self.assertEqual(replay.status_code, 200, replay.text)
            self.assertEqual(replay.json(), {**response, "session_id": sid})
            assert_rest_unfinished(active.character, active.world_state, "IN_COMBAT")
            self.assertEqual(active.serialize_game_state(), engine_before)
            self.assertEqual(active.rng.getstate(), rng_before)
            self.assertEqual(active.messages, messages_before)
            self.assertEqual(active_record.journal, journal_before)
            self.assertEqual(active_record.narrative_memory, memory_before)
            self.assertEqual(active_record.turn_action_receipts, receipts_before)
            self.assertEqual(store.get_campaign(campaign_id), stored_before)
            self.assertEqual(store.get_turn_action(campaign_id, request["action_id"]), receipt)
            self.assertEqual(manager.get_turn_action(active_record, request["action_id"]), receipt)
            self.assertEqual(store.get_turn_action(campaign_id, rest_request["action_id"]), rest_receipt)

        reopened_store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        manager = SessionManager(session_factory=scene, campaign_store=reopened_store)
        app = v1.create_app(session_manager=manager,
                            ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test") as http:
            resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            restored_record = manager.get(sid)
            restored = restored_record.game_session
            self.assertIsNot(restored, session)
            assert_rest_unfinished(restored.character, restored.world_state, "PENDING")
            self.assertEqual(restored.serialize_game_state(), before)
            self.assertIsNone(manager.get_turn_action(restored_record, request["action_id"]))
            self.assertIsNone(reopened_store.get_turn_action(campaign_id, request["action_id"]))
            self.assertEqual(reopened_store.get_campaign(campaign_id).history, stored.history)
            self.assertEqual(manager.get_turn_action(restored_record, rest_request["action_id"]), rest_receipt)
            with patch.object(restored, "start_combat", wraps=restored.start_combat) as start, \
                 patch.object(reopened_store, "save_campaign", wraps=reopened_store.save_campaign) as save:
                retried = await http.post(f"/api/game/sessions/{sid}/turn", json=request)
            self.assertEqual(retried.status_code, 200, retried.text)
            self.assertEqual(start.call_count, 1)
            self.assertEqual(start.call_args.args[0]["id"], npc["id"])
            self.assertEqual(save.call_count, 1)
            response = retried.json()
            self.assertTrue(response["state"]["combat"]["active"])
            self.assertTrue(response["state"]["pending_event_decisions"][0]["in_combat"])
            assert_rest_unfinished(restored.character, restored.world_state, "IN_COMBAT")
            committed = reopened_store.get_campaign(campaign_id)
            self.assertEqual(len(committed.history), len(stored.history) + 1)
            engine_save = committed.payload["engine_save"]
            self.assertEqual(engine_save, restored.serialize_game_state())
            assert_rest_unfinished(engine_save["player"], engine_save["world_state"], "IN_COMBAT")
            receipt = copy.deepcopy(reopened_store.get_turn_action(campaign_id, request["action_id"]))
            self.assertEqual(receipt["response"], response)
            await assert_replay(http, manager, reopened_store, sid)

        replay_store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        replay_manager = SessionManager(session_factory=scene, campaign_store=replay_store)
        replay_app = v1.create_app(session_manager=replay_manager,
                                   ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=replay_app),
                                     base_url="http://test") as http:
            resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            reloaded = replay_manager.get(sid).game_session
            self.assertIsNot(reloaded, restored)
            self.assertEqual(reloaded.serialize_game_state(), engine_save)
            self.assertEqual(replay_store.get_campaign(campaign_id).history, committed.history)
            for key in ("character", "spellcasting", "campaign_time", "pending_event_decisions", "combat"):
                self.assertEqual(resumed.json()["state"][key], response["state"][key])
            await assert_replay(http, replay_manager, replay_store, sid)

    async def test_interrupted_rest_window_closes_in_real_combat_then_exit_survives_resume_and_replay(self):
        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(
            species="Orc", race="Orc", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19, armor_class=30, cantrips=["Fire Bolt"],
            spells=["Magic Missile", "Shield"], **{"class": "Wizard"},
        )
        game.initialize_species_trait_state(session=session)
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        spell_scope.initialize(session)
        session.world_state["spellcasting_v1"]["slots"]["1"] = 0
        traits = copy.deepcopy(session.character["species_trait_state"])
        slots = copy.deepcopy(session.world_state["spellcasting_v1"]["slots"])
        npc = session.create_npc_from_ai({"name": "Rakip", "role": "Guard", "location": "tavern"})
        npc.update(current_hp=10, max_hp=10, armor_class=10, hostile=True, distance_ft=5)
        session.world_state.setdefault("monster_perception", {})[npc["id"]] = {"player": {"visible": True}}
        session.world_state["attack_environment"] = {"pairs": {
            "player|" + npc["id"]: {
                "distance_ft": 5, "attacker_sees_target": True,
                "target_sees_attacker": True, "cover": "none",
            },
            npc["id"] + "|player": {
                "distance_ft": 5, "attacker_sees_target": True,
                "target_sees_attacker": True, "cover": "none",
            },
        }}
        if not session.find_weapon_in_inventory("Kılıç")[0]:
            session.world_state["inventory"].append({"name": "Kılıç"})
        event(session, "rest-window-stop", 1200, 1212, behavior="INTERRUPTIVE",
              requires_decision=True, combat_npc_id=npc["id"],
              summary="A rival interrupts the rest.", effects=[flag("rest_window_encounter")])
        campaign_id = self.created["campaign_id"]
        interrupted = await self.http.post(
            f"/api/game/sessions/{self.sid}/species-actions",
            json={"action": "long_rest", "action_id": str(uuid4())},
        )
        self.assertEqual(interrupted.status_code, 200, interrupted.text)
        result = interrupted.json()["result"]["effects"]
        self.assertFalse(result["rest_completed"])
        self.assertTrue(result["time_result"]["interrupted"])
        self.assertEqual(result["time_result"]["elapsed_seconds"], 1200)
        self.assertEqual(result["time_result"]["remaining_seconds"], 8 * 3600 - 1200)
        canonical = copy.deepcopy(session.world_state["scheduled_events"][0]["canonical_result"])
        self.assertEqual(canonical, {"resolved_at": 1200, "effects_applied": 1})

        def assert_unfinished(character, world, status, elapsed):
            self.assertEqual(character["current_hp"], 7)
            # Combat legitimately advances this counter, but must not replenish
            # any of the species resources that a completed rest would restore.
            expected_traits = {**traits, "player_turn_counter": (elapsed - 1200) // 6}
            self.assertEqual(character["species_trait_state"], expected_traits)
            self.assertEqual(world["spellcasting_v1"]["slots"], slots)
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], elapsed)
            self.assertEqual(len(world["scheduled_events"]), 1)
            pending = events.pending_events(world)
            self.assertEqual(len(pending), 1)
            item = pending[0]
            self.assertEqual(item["event_id"], "rest-window-stop")
            self.assertEqual(item["status"], "OCCURRED")
            self.assertEqual(item["encounter_status"], "OBSERVED")
            self.assertEqual(item["decision_status"], status)
            self.assertEqual(item["player_decision"], "")
            self.assertEqual(item["combat_npc_id"], npc["id"])
            self.assertEqual(item["canonical_result"], canonical)
            self.assertTrue(world["flags"]["scheduled:rest_window_encounter"])
            public = events.public_pending(world)
            self.assertEqual(len(public), 1)
            self.assertEqual(public[0]["summary"], item["player_known_summary"])
            self.assertEqual(public[0]["in_combat"], status == "IN_COMBAT")
            self.assertEqual(world["combat"]["active"], status == "IN_COMBAT")

        # Keep the real event and combat scheduler running; only fix dice outcomes.
        with patch.object(events, "_occur", side_effect=AssertionError("Event effects applied again")), \
             patch("game.roll_initiative_player", return_value=20), \
             patch("game.roll_initiative", return_value=1):
            fight = await self.http.post(
                f"/api/game/sessions/{self.sid}/turn",
                json={"message": "Savaşmayı seçiyorum.", "action_id": str(uuid4())},
            )
        self.assertEqual(fight.status_code, 200, fight.text)
        assert_unfinished(session.character, session.world_state, "IN_COMBAT", 1200)
        initial_round = session.world_state["combat"]["round"]
        for completed_rounds in range(1, 4):
            combat = session.world_state["combat"]
            with patch("game.roll_attack", return_value=1), \
                 patch("game.roll_d20", return_value=1), \
                 patch.object(events, "_occur", side_effect=AssertionError("Event effects applied again")), \
                 patch.object(session, "resolve_species_trait_action",
                              side_effect=AssertionError("Combat completed the interrupted rest")):
                advanced = await self.http.post(
                    f"/api/game/sessions/{self.sid}/turn",
                    json={
                        "message": "End this combat turn.", "action_id": str(uuid4()),
                        "combat_id": combat["combat_id"], "combat_round": combat["round"],
                        "combat_turn_index": combat["current_turn_index"],
                        "combat_action": {"steps": [{"kind": "end_turn"}]},
                    },
                )
            self.assertEqual(advanced.status_code, 200, advanced.text)
            self.assertEqual(session.world_state["combat"]["round"], initial_round + completed_rounds)
            assert_unfinished(session.character, session.world_state, "IN_COMBAT", 1200 + 6 * completed_rounds)
            self.assertTrue(advanced.json()["state"]["pending_event_decisions"][0]["in_combat"])
            self.assertEqual(self.store.get_campaign(campaign_id).payload["engine_save"],
                             session.serialize_game_state())

        self.assertGreater(session.world_state["campaign_time"]["elapsed_seconds"], 1212)
        combat = session.world_state["combat"]
        request = {
            "message": "Rakip'e saldırıyorum.", "target_id": npc["id"], "action_id": str(uuid4()),
            "combat_id": combat["combat_id"], "combat_round": combat["round"],
            "combat_turn_index": combat["current_turn_index"],
            "combat_action": {"steps": [{"kind": "attack", "target_id": npc["id"]}]},
        }
        with patch("game.roll_attack", return_value=20), patch("game.roll_damage", return_value=100), \
             patch.object(events, "_occur", side_effect=AssertionError("Exit reapplied event effects")), \
             patch.object(events, "combat_finished", wraps=events.combat_finished) as finish, \
             patch.object(session, "resolve_species_trait_action",
                          side_effect=AssertionError("Exit completed the interrupted rest")):
            exited = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=request)
        self.assertEqual(exited.status_code, 200, exited.text)
        self.assertEqual(finish.call_count, 1)
        response = exited.json()
        attack = response["combat_result"]["economy_steps"][0]["result"]
        self.assertEqual(attack["target_hp_after"], 0)
        self.assertEqual(attack["target_status"], "dead")
        assert_unfinished(session.character, session.world_state, "PENDING", 1218)
        self.assertFalse(response["state"]["pending_event_decisions"][0]["in_combat"])
        engine_save = copy.deepcopy(session.serialize_game_state())
        saved = self.store.get_campaign(campaign_id)
        self.assertEqual(saved.payload["engine_save"], engine_save)
        assert_unfinished(engine_save["player"], engine_save["world_state"], "PENDING", 1218)
        receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, request["action_id"]))
        self.assertEqual(receipt["response"], response)

        reopened_store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        manager = SessionManager(session_factory=scene, campaign_store=reopened_store)
        app = v1.create_app(session_manager=manager,
                            ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test") as http:
            with patch.object(events, "_occur", side_effect=AssertionError("Resume reapplied event effects")):
                resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            restored_record = manager.get(sid)
            restored = restored_record.game_session
            self.assertIsNot(restored, session)
            self.assertEqual(restored.serialize_game_state(), engine_save)
            self.assertEqual(reopened_store.get_campaign(campaign_id).history, saved.history)
            self.assertEqual(restored_record.combat_history, record.combat_history)
            assert_unfinished(restored.character, restored.world_state, "PENDING", 1218)
            for key in ("character", "spellcasting", "campaign_time", "pending_event_decisions", "combat"):
                self.assertEqual(resumed.json()["state"][key], response["state"][key])
            snapshot = copy.deepcopy((
                restored.serialize_game_state(), restored.messages, restored_record.journal,
                restored_record.narrative_memory, restored_record.combat_history,
                restored_record.turn_action_receipts,
            ))
            rng = restored.rng.getstate()
            stored_before_replay = reopened_store.get_campaign(campaign_id)
            with patch.object(restored, "run_player_turn", side_effect=AssertionError("Replay ran a turn")), \
                 patch.object(events, "_occur", side_effect=AssertionError("Replay reapplied event effects")), \
                 patch.object(events, "combat_finished", side_effect=AssertionError("Replay exited combat again")), \
                 patch.object(restored, "resolve_species_trait_action",
                              side_effect=AssertionError("Replay completed the interrupted rest")), \
                 patch.object(manager, "autosave_turn", side_effect=AssertionError("Replay saved a turn")):
                replay = await http.post(f"/api/game/sessions/{sid}/turn", json=request)
            self.assertEqual(replay.status_code, 200, replay.text)
            self.assertEqual(replay.json(), {**response, "session_id": sid})
            assert_unfinished(restored.character, restored.world_state, "PENDING", 1218)
            self.assertEqual((
                restored.serialize_game_state(), restored.messages, restored_record.journal,
                restored_record.narrative_memory, restored_record.combat_history,
                restored_record.turn_action_receipts,
            ), snapshot)
            self.assertEqual(restored.rng.getstate(), rng)
            self.assertEqual(reopened_store.get_campaign(campaign_id), stored_before_replay)
            self.assertEqual(reopened_store.get_turn_action(campaign_id, request["action_id"]), receipt)
            self.assertEqual(manager.get_turn_action(restored_record, request["action_id"]), receipt)

    @expects_error_logs({"Campaign autosave failed": 1})
    async def test_interrupted_rest_combat_exit_failed_save_rolls_back_then_reopens_retries_and_replays(self):
        await self.assert_interrupted_rest_exit_save_failure(window_expired=False)

    @expects_error_logs({"Campaign autosave failed": 1})
    async def test_expired_interrupted_rest_combat_exit_failed_save_rolls_back_then_reopens_retries_and_replays(self):
        await self.assert_interrupted_rest_exit_save_failure(window_expired=True)

    async def assert_interrupted_rest_exit_save_failure(self, *, window_expired):
        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(
            species="Orc", race="Orc", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19, armor_class=30, cantrips=["Fire Bolt"],
            spells=["Magic Missile", "Shield"], **{"class": "Wizard"},
        )
        game.initialize_species_trait_state(session=session)
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        spell_scope.initialize(session)
        session.world_state["spellcasting_v1"]["slots"]["1"] = 0
        session.world_state["spellcasting_v1"]["slot_turn"] = ["previous-combat", 1, 1]
        traits = copy.deepcopy(session.character["species_trait_state"])
        spells = copy.deepcopy(session.world_state["spellcasting_v1"])
        npc = session.create_npc_from_ai({"name": "Rakip", "role": "Guard", "location": "tavern"})
        npc.update(current_hp=10, max_hp=10, armor_class=10, hostile=True, distance_ft=5)
        session.world_state.setdefault("monster_perception", {})[npc["id"]] = {"player": {"visible": True}}
        session.world_state["attack_environment"] = {"pairs": {
            "player|" + npc["id"]: {
                "distance_ft": 5, "attacker_sees_target": True,
                "target_sees_attacker": True, "cover": "none",
            },
            npc["id"] + "|player": {
                "distance_ft": 5, "attacker_sees_target": True,
                "target_sees_attacker": True, "cover": "none",
            },
        }}
        if not session.find_weapon_in_inventory("Kılıç")[0]:
            session.world_state["inventory"].append({"name": "Kılıç"})
        window_end = 1212 if window_expired else 1800
        event(session, "rest-exit-stop", 1200, window_end, behavior="INTERRUPTIVE",
              requires_decision=True, combat_npc_id=npc["id"],
              summary="A rival interrupts the rest.", effects=[flag("rest_exit_encounter")])
        campaign_id = self.created["campaign_id"]
        rest_request = {"action": "long_rest", "action_id": str(uuid4())}
        interrupted = await self.http.post(
            f"/api/game/sessions/{self.sid}/species-actions", json=rest_request,
        )
        self.assertEqual(interrupted.status_code, 200, interrupted.text)
        rest_response = interrupted.json()
        self.assertFalse(rest_response["result"]["effects"]["rest_completed"])
        self.assertTrue(rest_response["result"]["effects"]["time_result"]["interrupted"])
        self.assertEqual(rest_response["result"]["effects"]["time_result"]["remaining_seconds"],
                         8 * 3600 - 1200)
        canonical = copy.deepcopy(session.world_state["scheduled_events"][0]["canonical_result"])
        self.assertEqual(canonical, {"resolved_at": 1200, "effects_applied": 1})
        partial_clock = copy.deepcopy(session.world_state["campaign_time"])
        fight_request = {"message": "Savaşmayı seçiyorum.", "action_id": str(uuid4())}
        with patch("game.roll_initiative_player", return_value=20), \
             patch("game.roll_initiative", return_value=1), \
             patch.object(events, "_occur", side_effect=AssertionError("Fight reapplied event effects")):
            fight = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=fight_request)
        self.assertEqual(fight.status_code, 200, fight.text)
        prior_requests = [rest_request, fight_request]
        if window_expired:
            initial_round = session.world_state["combat"]["round"]
            # Cross the window using actual API combat rounds, not clock edits.
            for completed_rounds in range(1, 4):
                active_combat = session.world_state["combat"]
                round_request = {
                    "message": "End this combat turn.", "action_id": str(uuid4()),
                    "combat_id": active_combat["combat_id"],
                    "combat_round": active_combat["round"],
                    "combat_turn_index": active_combat["current_turn_index"],
                    "combat_action": {"steps": [{"kind": "end_turn"}]},
                }
                with patch("game.roll_attack", return_value=1), \
                     patch("game.roll_d20", return_value=1), \
                     patch.object(events, "_occur", side_effect=AssertionError("Round reapplied event effects")), \
                     patch.object(session, "resolve_species_trait_action",
                                  side_effect=AssertionError("Round completed the interrupted rest")):
                    advanced = await self.http.post(
                        f"/api/game/sessions/{self.sid}/turn", json=round_request,
                    )
                self.assertEqual(advanced.status_code, 200, advanced.text)
                self.assertEqual(session.world_state["combat"]["round"], initial_round + completed_rounds)
                self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"],
                                 1200 + 6 * completed_rounds)
                self.assertEqual(session.character["current_hp"], 7)
                self.assertEqual(session.character["species_trait_state"],
                                 {**traits, "player_turn_counter": completed_rounds})
                self.assertEqual(session.world_state["spellcasting_v1"]["slots"], spells["slots"])
                self.assertEqual(session.world_state["scheduled_events"][0]["canonical_result"], canonical)
                self.assertTrue(advanced.json()["state"]["pending_event_decisions"][0]["in_combat"])
                self.assertEqual(self.store.get_campaign(campaign_id).payload["engine_save"],
                                 session.serialize_game_state())
                prior_requests.append(round_request)
            # Turn counters/slot bookkeeping may change in combat; resources stay depleted.
            traits = copy.deepcopy(session.character["species_trait_state"])
            spells = copy.deepcopy(session.world_state["spellcasting_v1"])
            partial_clock = copy.deepcopy(session.world_state["campaign_time"])
            self.assertGreater(partial_clock["elapsed_seconds"], window_end)
        prior_receipts = {
            request["action_id"]: copy.deepcopy(self.store.get_turn_action(campaign_id, request["action_id"]))
            for request in prior_requests
        }
        combat = copy.deepcopy(session.world_state["combat"])

        def assert_rest_unfinished(character, world, status):
            self.assertEqual(character["current_hp"], 7)
            self.assertLess(character["current_hp"], character["max_hp"])
            self.assertEqual(character["species_trait_state"], traits)
            self.assertEqual(character["species_trait_state"]["adrenaline_rush_uses_remaining"], 0)
            self.assertEqual(world["spellcasting_v1"], spells)
            self.assertEqual(world["spellcasting_v1"]["slots"]["1"], 0)
            self.assertEqual(world["campaign_time"], partial_clock)
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], 1218 if window_expired else 1200)
            if window_expired:
                self.assertGreater(world["campaign_time"]["elapsed_seconds"], window_end)
            self.assertEqual(len(world["scheduled_events"]), 1)
            pending = events.pending_events(world)
            self.assertEqual(len(pending), 1)
            item = pending[0]
            self.assertEqual(item["event_id"], "rest-exit-stop")
            self.assertEqual(item["status"], "OCCURRED")
            self.assertEqual(item["encounter_status"], "OBSERVED")
            self.assertEqual(item["decision_status"], status)
            self.assertEqual(item["player_decision"], "")
            self.assertEqual(item["combat_npc_id"], npc["id"])
            self.assertEqual(item["canonical_result"], canonical)
            self.assertTrue(world["flags"]["scheduled:rest_exit_encounter"])
            self.assertEqual(world["combat"]["active"], status == "IN_COMBAT")
            self.assertEqual(events.public_pending(world)[0]["in_combat"], status == "IN_COMBAT")
            if status == "IN_COMBAT":
                self.assertEqual(world["combat"], combat)
                target = next(n for n in world["npcs"] if n["id"] == npc["id"])
                self.assertEqual(target["current_hp"], 10)

        assert_rest_unfinished(session.character, session.world_state, "IN_COMBAT")
        before = copy.deepcopy(session.serialize_game_state())
        rng = session.rng.getstate()
        messages = copy.deepcopy(session.messages)
        journal = copy.deepcopy(record.journal)
        memory = copy.deepcopy(record.narrative_memory)
        history = copy.deepcopy(record.combat_history)
        receipts = copy.deepcopy(record.turn_action_receipts)
        stored = self.store.get_campaign(campaign_id)
        self.assertEqual(stored.payload["engine_save"], before)
        # An actual supported API attack ends the encounter; do not call end_combat directly.
        request = {
            "message": "Rakip'e saldırıyorum.", "target_id": npc["id"],
            "action_id": str(uuid4()), "combat_id": combat["combat_id"],
            "combat_round": combat["round"], "combat_turn_index": combat["current_turn_index"],
            "combat_action": {"steps": [{"kind": "attack", "target_id": npc["id"]}]},
        }

        def reject_exit(*args, **kwargs):
            assert_rest_unfinished(session.character, session.world_state, "PENDING")
            target = next(n for n in session.world_state["npcs"] if n["id"] == npc["id"])
            self.assertEqual(target["current_hp"], 0)
            receipt = kwargs["turn_action_receipt"]
            self.assertEqual(receipt["action_id"], request["action_id"])
            attack_result = receipt["response"]["combat_result"]["economy_steps"][0]["result"]
            self.assertEqual(attack_result["target_hp_after"], 0)
            self.assertEqual(attack_result["target_status"], "dead")
            self.assertFalse(receipt["response"]["state"]["combat"]["active"])
            self.assertFalse(receipt["response"]["state"]["pending_event_decisions"][0]["in_combat"])
            raise CampaignStorageError("test interrupted rest combat exit autosave failure")

        with patch("game.roll_attack", return_value=20), patch("game.roll_damage", return_value=100), \
             patch.object(events, "_occur", side_effect=AssertionError("Failed exit reapplied event effects")), \
             patch.object(session, "resolve_species_trait_action",
                          side_effect=AssertionError("Failed exit completed the interrupted rest")), \
             patch.object(events, "combat_finished", wraps=events.combat_finished) as finish, \
             patch.object(self.store, "save_campaign", side_effect=reject_exit) as save:
            failed = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=request)
        self.assertEqual(failed.status_code, 503, failed.text)
        self.assertEqual(finish.call_count, 1)
        self.assertEqual(save.call_count, 1)
        assert_rest_unfinished(session.character, session.world_state, "IN_COMBAT")
        self.assertEqual(session.serialize_game_state(), before)
        self.assertEqual(session.rng.getstate(), rng)
        self.assertEqual(session.messages, messages)
        self.assertEqual(record.journal, journal)
        self.assertEqual(record.narrative_memory, memory)
        self.assertEqual(record.combat_history, history)
        self.assertEqual(record.turn_action_receipts, receipts)
        self.assertEqual(self.store.get_campaign(campaign_id), stored)
        self.assertIsNone(self.manager.get_turn_action(record, request["action_id"]))
        self.assertIsNone(self.store.get_turn_action(campaign_id, request["action_id"]))

        async def assert_replay(http, manager, store, sid):
            active_record = manager.get(sid)
            active = active_record.game_session
            snapshot = copy.deepcopy((
                active.serialize_game_state(), active.messages, active_record.journal,
                active_record.narrative_memory, active_record.combat_history,
                active_record.turn_action_receipts,
            ))
            rng_before = active.rng.getstate()
            stored_before = store.get_campaign(campaign_id)
            with patch.object(active, "run_player_turn",
                              side_effect=AssertionError("Replay executed another turn")), \
                 patch.object(events, "_occur", side_effect=AssertionError("Replay reapplied event effects")), \
                 patch.object(events, "combat_finished",
                              side_effect=AssertionError("Replay returned the event to pending again")), \
                 patch.object(active, "resolve_species_trait_action",
                              side_effect=AssertionError("Replay completed the interrupted rest")), \
                 patch.object(manager, "autosave_turn",
                              side_effect=AssertionError("Replay saved another turn")):
                replay = await http.post(f"/api/game/sessions/{sid}/turn", json=request)
            self.assertEqual(replay.status_code, 200, replay.text)
            self.assertEqual(replay.json(), {**response, "session_id": sid})
            assert_rest_unfinished(active.character, active.world_state, "PENDING")
            self.assertEqual((
                active.serialize_game_state(), active.messages, active_record.journal,
                active_record.narrative_memory, active_record.combat_history,
                active_record.turn_action_receipts,
            ), snapshot)
            self.assertEqual(active.rng.getstate(), rng_before)
            self.assertEqual(store.get_campaign(campaign_id), stored_before)
            self.assertEqual(store.get_turn_action(campaign_id, request["action_id"]), receipt)
            self.assertEqual(manager.get_turn_action(active_record, request["action_id"]), receipt)
            for identity, prior in prior_receipts.items():
                self.assertEqual(store.get_turn_action(campaign_id, identity), prior)

        reopened_store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        manager = SessionManager(session_factory=scene, campaign_store=reopened_store)
        app = v1.create_app(session_manager=manager,
                            ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test") as http:
            with patch.object(events, "_occur", side_effect=AssertionError("Resume reapplied event effects")):
                resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            restored_record = manager.get(sid)
            restored = restored_record.game_session
            self.assertIsNot(restored, session)
            self.assertEqual(restored.serialize_game_state(), before)
            self.assertEqual(restored.rng.getstate(), rng)
            assert_rest_unfinished(restored.character, restored.world_state, "IN_COMBAT")
            self.assertEqual(restored_record.combat_history, history)
            self.assertEqual(reopened_store.get_campaign(campaign_id).history, stored.history)
            self.assertIsNone(manager.get_turn_action(restored_record, request["action_id"]))
            self.assertIsNone(reopened_store.get_turn_action(campaign_id, request["action_id"]))
            with patch("game.roll_attack", return_value=20) as attack, \
                 patch("game.roll_damage", return_value=100) as damage, \
                 patch.object(events, "_occur", side_effect=AssertionError("Retry reapplied event effects")), \
                 patch.object(events, "combat_finished", wraps=events.combat_finished) as finish, \
                 patch.object(restored, "resolve_species_trait_action",
                              side_effect=AssertionError("Combat exit completed the interrupted rest")), \
                 patch.object(reopened_store, "save_campaign", wraps=reopened_store.save_campaign) as save:
                retried = await http.post(f"/api/game/sessions/{sid}/turn", json=request)
            self.assertEqual(retried.status_code, 200, retried.text)
            self.assertEqual(attack.call_count, 1)
            self.assertEqual(damage.call_count, 1)
            self.assertEqual(finish.call_count, 1)
            self.assertEqual(save.call_count, 1)
            response = retried.json()
            attack_result = response["combat_result"]["economy_steps"][0]["result"]
            self.assertEqual(attack_result["target_hp_after"], 0)
            self.assertEqual(attack_result["target_status"], "dead")
            assert_rest_unfinished(restored.character, restored.world_state, "PENDING")
            committed = reopened_store.get_campaign(campaign_id)
            self.assertEqual(len(committed.history), len(stored.history) + 1)
            self.assertEqual(committed.history[:-1], stored.history)
            self.assertEqual(len(restored_record.combat_history), len(history) + 1)
            self.assertEqual(restored_record.combat_history[:-1], history)
            engine_save = copy.deepcopy(committed.payload["engine_save"])
            self.assertEqual(engine_save, restored.serialize_game_state())
            assert_rest_unfinished(engine_save["player"], engine_save["world_state"], "PENDING")
            receipt = copy.deepcopy(reopened_store.get_turn_action(campaign_id, request["action_id"]))
            self.assertEqual(receipt["response"], response)
            await assert_replay(http, manager, reopened_store, sid)

        replay_store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        replay_manager = SessionManager(session_factory=scene, campaign_store=replay_store)
        replay_app = v1.create_app(session_manager=replay_manager,
                                   ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=replay_app),
                                     base_url="http://test") as http:
            with patch.object(events, "_occur", side_effect=AssertionError("Reload reapplied event effects")):
                resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            reloaded_record = replay_manager.get(sid)
            reloaded = reloaded_record.game_session
            self.assertIsNot(reloaded, restored)
            self.assertEqual(reloaded.serialize_game_state(), engine_save)
            self.assertEqual(reloaded_record.combat_history, restored_record.combat_history)
            self.assertEqual(replay_store.get_campaign(campaign_id).history, committed.history)
            for key in ("character", "spellcasting", "campaign_time", "pending_event_decisions", "combat"):
                self.assertEqual(resumed.json()["state"][key], response["state"][key])
            await assert_replay(http, replay_manager, replay_store, sid)

    @expects_error_logs({"Campaign autosave failed": 1})
    async def test_expired_interrupted_rest_decision_failed_save_reopens_retries_and_replays(self):
        await self.assert_expired_rest_recovery_save_failure(reopen_failed_rest=False)

    @expects_error_logs({"Campaign autosave failed": 1})
    async def test_failed_post_combat_rest_reopens_retries_and_replays_after_another_reopen(self):
        await self.assert_expired_rest_recovery_save_failure(reopen_failed_rest=True)

    @expects_error_logs({"Campaign autosave failed": 1})
    async def test_failed_post_combat_rest_fails_again_after_reopen_then_reopens_recovers_and_replays(self):
        await self.assert_expired_rest_recovery_save_failure(
            reopen_failed_rest=True, fail_reopened_rest=True,
        )

    async def assert_expired_rest_recovery_save_failure(
        self, *, reopen_failed_rest, fail_reopened_rest=False,
    ):
        record = self.manager.get(self.sid)
        session = record.game_session
        session.character.update(
            species="Orc", race="Orc", level=1, proficiency_bonus=2,
            current_hp=7, max_hp=19, armor_class=30, cantrips=["Fire Bolt"],
            spells=["Magic Missile", "Shield"], **{"class": "Wizard"},
        )
        game.initialize_species_trait_state(session=session)
        full_traits = copy.deepcopy(session.character["species_trait_state"])
        session.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        session.character["species_trait_state"]["relentless_endurance_available"] = False
        spell_scope.initialize(session)
        full_slots = copy.deepcopy(session.world_state["spellcasting_v1"]["slots"])
        self.assertEqual(full_slots, {"1": 2})
        session.world_state["spellcasting_v1"]["slots"]["1"] = 0
        session.world_state["spellcasting_v1"]["slot_turn"] = ["previous-combat", 1, 1]
        initial_traits = copy.deepcopy(session.character["species_trait_state"])
        npc = session.create_npc_from_ai({"name": "Rakip", "role": "Guard", "location": "tavern"})
        npc.update(current_hp=10, max_hp=10, armor_class=10, hostile=True, distance_ft=5)
        session.world_state.setdefault("monster_perception", {})[npc["id"]] = {"player": {"visible": True}}
        session.world_state["attack_environment"] = {"pairs": {
            "player|" + npc["id"]: {
                "distance_ft": 5, "attacker_sees_target": True,
                "target_sees_attacker": True, "cover": "none",
            },
            npc["id"] + "|player": {
                "distance_ft": 5, "attacker_sees_target": True,
                "target_sees_attacker": True, "cover": "none",
            },
        }}
        if not session.find_weapon_in_inventory("Kılıç")[0]:
            session.world_state["inventory"].append({"name": "Kılıç"})
        event_id = "rest-expired-decision-stop"
        window_end = 1212
        event(session, event_id, 1200, window_end, behavior="INTERRUPTIVE",
              requires_decision=True, combat_npc_id=npc["id"],
              summary="A rival interrupts the rest.", effects=[flag("rest_expired_decision_encounter")])
        campaign_id = self.created["campaign_id"]
        rest_request = {"action": "long_rest", "action_id": str(uuid4())}
        interrupted = await self.http.post(
            f"/api/game/sessions/{self.sid}/species-actions", json=rest_request,
        )
        self.assertEqual(interrupted.status_code, 200, interrupted.text)
        rest_effects = interrupted.json()["result"]["effects"]
        self.assertFalse(rest_effects["rest_completed"])
        self.assertTrue(rest_effects["time_result"]["interrupted"])
        self.assertEqual(rest_effects["time_result"]["elapsed_seconds"], 1200)
        self.assertEqual(rest_effects["time_result"]["remaining_seconds"], 8 * 3600 - 1200)
        canonical = copy.deepcopy(session.world_state["scheduled_events"][0]["canonical_result"])
        self.assertEqual(canonical, {"resolved_at": 1200, "effects_applied": 1})
        prior_responses = [(rest_request, interrupted.json())]
        fight_request = {"message": "Savaşmayı seçiyorum.", "action_id": str(uuid4())}
        with patch("game.roll_initiative_player", return_value=20), \
             patch("game.roll_initiative", return_value=1), \
             patch.object(events, "_occur", side_effect=AssertionError("Fight reapplied event effects")):
            fight = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=fight_request)
        self.assertEqual(fight.status_code, 200, fight.text)
        prior_responses.append((fight_request, fight.json()))
        initial_round = session.world_state["combat"]["round"]
        # Expire the window through the public combat API, not a clock edit.
        for completed_rounds in range(1, 4):
            combat = session.world_state["combat"]
            round_request = {
                "message": "End this combat turn.", "action_id": str(uuid4()),
                "combat_id": combat["combat_id"], "combat_round": combat["round"],
                "combat_turn_index": combat["current_turn_index"],
                "combat_action": {"steps": [{"kind": "end_turn"}]},
            }
            with patch("game.roll_attack", return_value=1), patch("game.roll_d20", return_value=1), \
                 patch.object(events, "_occur", side_effect=AssertionError("Round reapplied event effects")), \
                 patch.object(session, "resolve_species_trait_action",
                              side_effect=AssertionError("Round completed the interrupted rest")):
                advanced = await self.http.post(
                    f"/api/game/sessions/{self.sid}/turn", json=round_request,
                )
            self.assertEqual(advanced.status_code, 200, advanced.text)
            self.assertEqual(session.world_state["combat"]["round"], initial_round + completed_rounds)
            self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"],
                             1200 + 6 * completed_rounds)
            self.assertEqual(session.character["current_hp"], 7)
            self.assertEqual(session.character["species_trait_state"],
                             {**initial_traits, "player_turn_counter": completed_rounds})
            self.assertEqual(session.world_state["spellcasting_v1"]["slots"], {"1": 0})
            self.assertTrue(advanced.json()["state"]["pending_event_decisions"][0]["in_combat"])
            prior_responses.append((round_request, advanced.json()))
        self.assertGreater(session.world_state["campaign_time"]["elapsed_seconds"], window_end)
        combat = session.world_state["combat"]
        exit_request = {
            "message": "Rakip'e saldırıyorum.", "target_id": npc["id"], "action_id": str(uuid4()),
            "combat_id": combat["combat_id"], "combat_round": combat["round"],
            "combat_turn_index": combat["current_turn_index"],
            "combat_action": {"steps": [{"kind": "attack", "target_id": npc["id"]}]},
        }
        # Combat exit must commit successfully: only the later decision save fails.
        with patch("game.roll_attack", return_value=20), patch("game.roll_damage", return_value=100), \
             patch.object(events, "_occur", side_effect=AssertionError("Exit reapplied event effects")), \
             patch.object(events, "combat_finished", wraps=events.combat_finished) as finish, \
             patch.object(session, "resolve_species_trait_action",
                          side_effect=AssertionError("Exit completed the interrupted rest")):
            exited = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=exit_request)
        self.assertEqual(exited.status_code, 200, exited.text)
        self.assertEqual(finish.call_count, 1)
        exit_response = exited.json()
        attack = exit_response["combat_result"]["economy_steps"][0]["result"]
        self.assertEqual(attack["target_hp_after"], 0)
        self.assertEqual(attack["target_status"], "dead")
        self.assertFalse(exit_response["state"]["pending_event_decisions"][0]["in_combat"])
        prior_responses.append((exit_request, exit_response))
        traits = copy.deepcopy(session.character["species_trait_state"])
        spells = copy.deepcopy(session.world_state["spellcasting_v1"])
        partial_clock = copy.deepcopy(session.world_state["campaign_time"])

        def assert_unfinished(character, world, status):
            self.assertEqual(character["current_hp"], 7)
            self.assertLess(character["current_hp"], character["max_hp"])
            self.assertEqual(character["species_trait_state"], traits)
            self.assertEqual(character["species_trait_state"]["adrenaline_rush_uses_remaining"], 0)
            self.assertEqual(world["spellcasting_v1"], spells)
            self.assertEqual(world["spellcasting_v1"]["slots"], {"1": 0})
            self.assertEqual(world["campaign_time"], partial_clock)
            self.assertEqual(world["campaign_time"]["elapsed_seconds"], 1218)
            self.assertGreater(world["campaign_time"]["elapsed_seconds"], window_end)
            self.assertFalse(world["combat"]["active"])
            target = next(n for n in world["npcs"] if n["id"] == npc["id"])
            self.assertEqual(target["current_hp"], 0)
            self.assertEqual(len(world["scheduled_events"]), 1)
            item = world["scheduled_events"][0]
            self.assertEqual(item["event_id"], event_id)
            self.assertEqual(item["status"], "OCCURRED")
            self.assertEqual(item["encounter_status"], "OBSERVED")
            self.assertEqual(item["decision_status"], status)
            self.assertEqual(item["player_decision"], "" if status == "PENDING" else "interact")
            self.assertEqual(item["canonical_result"], canonical)
            self.assertTrue(world["flags"]["scheduled:rest_expired_decision_encounter"])
            self.assertEqual([e["event_id"] for e in events.pending_events(world)],
                             [event_id] if status == "PENDING" else [])
            self.assertEqual(len(events.public_pending(world)), 1 if status == "PENDING" else 0)

        def snapshot(active_record):
            active = active_record.game_session
            return copy.deepcopy((
                active.serialize_game_state(), active.rng.getstate(), active.messages,
                active_record.journal, active_record.narrative_memory,
                active_record.combat_history, active_record.turn_action_receipts,
            ))

        prior_receipts = {}
        for prior_request, prior_response in prior_responses:
            identity = prior_request["action_id"]
            receipt = copy.deepcopy(self.store.get_turn_action(campaign_id, identity))
            self.assertEqual(receipt["response"], prior_response)
            prior_receipts[identity] = receipt

        def assert_prior_receipts(manager, store, active_record):
            for identity, receipt in prior_receipts.items():
                self.assertEqual(store.get_turn_action(campaign_id, identity), receipt)
                self.assertEqual(manager.get_turn_action(active_record, identity), receipt)

        assert_unfinished(session.character, session.world_state, "PENDING")
        before = snapshot(record)
        stored = self.store.get_campaign(campaign_id)
        self.assertEqual(stored.payload["engine_save"], before[0])
        assert_prior_receipts(self.manager, self.store, record)
        request = {"message": "Konuşmayı seçiyorum.", "action_id": str(uuid4())}

        def reject_decision(*args, **kwargs):
            # Prove the supported decision resolved before persistence rejected it.
            assert_unfinished(session.character, session.world_state, "RESOLVED")
            receipt = kwargs["turn_action_receipt"]
            self.assertEqual(receipt["action_id"], request["action_id"])
            self.assertEqual(receipt["response"]["state"]["pending_event_decisions"], [])
            raise CampaignStorageError("test expired rest final decision autosave failure")

        with patch.object(events, "_occur", side_effect=AssertionError("Decision reapplied event effects")), \
             patch.object(session, "resolve_species_trait_action",
                          side_effect=AssertionError("Decision completed the interrupted rest")), \
             patch.object(self.store, "save_campaign", side_effect=reject_decision) as save:
            failed = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=request)
        self.assertEqual(failed.status_code, 503, failed.text)
        self.assertEqual(save.call_count, 1)
        assert_unfinished(session.character, session.world_state, "PENDING")
        self.assertEqual(snapshot(record), before)
        self.assertEqual(self.store.get_campaign(campaign_id), stored)
        self.assertIsNone(self.manager.get_turn_action(record, request["action_id"]))
        self.assertIsNone(self.store.get_turn_action(campaign_id, request["action_id"]))
        self.assertNotIn(request["action_id"], record.turn_action_receipts)
        assert_prior_receipts(self.manager, self.store, record)

        async def assert_replay(http, manager, store, sid):
            active_record = manager.get(sid)
            active = active_record.game_session
            replay_before = snapshot(active_record)
            stored_before = store.get_campaign(campaign_id)
            with patch.object(active, "run_player_turn", side_effect=AssertionError("Replay ran a turn")), \
                 patch.object(events, "_occur", side_effect=AssertionError("Replay reapplied event effects")), \
                 patch.object(active, "resolve_species_trait_action",
                              side_effect=AssertionError("Replay completed the interrupted rest")), \
                 patch.object(manager, "autosave_turn", side_effect=AssertionError("Replay saved a turn")):
                replay = await http.post(f"/api/game/sessions/{sid}/turn", json=request)
            self.assertEqual(replay.status_code, 200, replay.text)
            self.assertEqual(replay.json(), {**response, "session_id": sid})
            assert_unfinished(active.character, active.world_state, "RESOLVED")
            self.assertEqual(snapshot(active_record), replay_before)
            self.assertEqual(store.get_campaign(campaign_id), stored_before)
            self.assertEqual(store.get_turn_action(campaign_id, request["action_id"]), accepted_receipt)
            self.assertEqual(manager.get_turn_action(active_record, request["action_id"]), accepted_receipt)
            assert_prior_receipts(manager, store, active_record)

        reopened_store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        manager = SessionManager(session_factory=scene, campaign_store=reopened_store)
        app = v1.create_app(session_manager=manager,
                            ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test") as http:
            with patch.object(events, "_occur", side_effect=AssertionError("Resume reapplied event effects")):
                resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            self.assertNotEqual(sid, self.sid)
            restored_record = manager.get(sid)
            restored = restored_record.game_session
            self.assertIsNot(restored, session)
            self.assertEqual(restored.serialize_game_state(), before[0])
            self.assertEqual(restored.rng.getstate(), before[1])
            self.assertEqual(restored_record.journal, record.journal)
            self.assertEqual(restored_record.narrative_memory, record.narrative_memory)
            self.assertEqual(restored_record.combat_history, record.combat_history)
            self.assertEqual(reopened_store.get_campaign(campaign_id).history, stored.history)
            assert_unfinished(restored.character, restored.world_state, "PENDING")
            assert_prior_receipts(manager, reopened_store, restored_record)
            self.assertIsNone(manager.get_turn_action(restored_record, request["action_id"]))
            self.assertIsNone(reopened_store.get_turn_action(campaign_id, request["action_id"]))
            for key in ("character", "spellcasting", "campaign_time", "pending_event_decisions", "combat"):
                self.assertEqual(resumed.json()["state"][key], exit_response["state"][key])
            with patch.object(events, "_occur", side_effect=AssertionError("Retry reapplied event effects")), \
                 patch.object(restored, "resolve_species_trait_action",
                              side_effect=AssertionError("Retry completed the interrupted rest")), \
                 patch.object(reopened_store, "save_campaign", wraps=reopened_store.save_campaign) as save:
                retried = await http.post(f"/api/game/sessions/{sid}/turn", json=request)
            self.assertEqual(retried.status_code, 200, retried.text)
            self.assertEqual(save.call_count, 1)
            response = retried.json()
            self.assertEqual(response["state"]["pending_event_decisions"], [])
            assert_unfinished(restored.character, restored.world_state, "RESOLVED")
            committed = reopened_store.get_campaign(campaign_id)
            self.assertEqual(len(committed.history), len(stored.history) + 1)
            self.assertEqual(committed.history[:-1], stored.history)
            self.assertEqual(restored_record.combat_history, record.combat_history)
            engine_save = copy.deepcopy(committed.payload["engine_save"])
            self.assertEqual(engine_save, restored.serialize_game_state())
            assert_unfinished(engine_save["player"], engine_save["world_state"], "RESOLVED")
            accepted_receipt = copy.deepcopy(reopened_store.get_turn_action(campaign_id, request["action_id"]))
            self.assertEqual(accepted_receipt["response"], response)
            assert_prior_receipts(manager, reopened_store, restored_record)
            await assert_replay(http, manager, reopened_store, sid)

        # The accepted decision receipt must also replay from disk with fresh owners.
        replay_store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        replay_manager = SessionManager(session_factory=scene, campaign_store=replay_store)
        replay_app = v1.create_app(session_manager=replay_manager,
                                   ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with AsyncExitStack() as clients, \
                httpx.AsyncClient(transport=httpx.ASGITransport(app=replay_app),
                                     base_url="http://test") as http:
            with patch.object(events, "_occur", side_effect=AssertionError("Reload reapplied event effects")):
                resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            reloaded_record = replay_manager.get(sid)
            self.assertIsNot(reloaded_record.game_session, restored)
            self.assertEqual(reloaded_record.game_session.serialize_game_state(), engine_save)
            self.assertEqual(replay_store.get_campaign(campaign_id).history, committed.history)
            self.assertEqual(reloaded_record.combat_history, restored_record.combat_history)
            await assert_replay(http, replay_manager, replay_store, sid)

            # A resolved, expired interruption must not prevent a separate rest.
            # Use the freshly reopened owners, not the pre-resume session.
            active = reloaded_record.game_session
            resolved_events = copy.deepcopy(active.world_state["scheduled_events"])
            resolved_combat = copy.deepcopy(active.world_state["combat"])
            resolved_npcs = copy.deepcopy(active.world_state["npcs"])
            resolved_flags = copy.deepcopy(active.world_state["flags"])
            before_rest = snapshot(reloaded_record)
            stored_before_rest = replay_store.get_campaign(campaign_id)
            new_rest_request = {"action": "long_rest", "action_id": str(uuid4())}
            self.assertNotIn(new_rest_request["action_id"], prior_receipts)
            self.assertNotEqual(new_rest_request["action_id"], request["action_id"])
            assert_unfinished(active.character, active.world_state, "RESOLVED")

            def assert_recovered(character, world):
                self.assertEqual(character["current_hp"], 19)
                self.assertEqual(character["current_hp"], character["max_hp"])
                self.assertEqual(character["species_trait_state"], full_traits)
                self.assertEqual(character["species_trait_state"]["adrenaline_rush_uses_remaining"], 2)
                self.assertTrue(character["species_trait_state"]["relentless_endurance_available"])
                self.assertEqual(world["spellcasting_v1"]["slots"], full_slots)
                self.assertEqual(world["spellcasting_v1"]["slot_turn"], spells["slot_turn"])
                self.assertEqual(world["campaign_time"]["elapsed_seconds"], 1218 + 8 * 3600)
                self.assertEqual(world["scheduled_events"], resolved_events)
                self.assertEqual(world["scheduled_events"][0]["canonical_result"], canonical)
                self.assertEqual(world["combat"], resolved_combat)
                self.assertEqual(world["npcs"], resolved_npcs)
                self.assertEqual(world["flags"], resolved_flags)
                self.assertEqual(events.pending_events(world), [])
                self.assertEqual(events.public_pending(world), [])

            def assert_rest_response(rest_response):
                effects = rest_response["result"]["effects"]
                self.assertEqual(rest_response["result"]["action"], "long_rest")
                self.assertEqual(effects["refreshed"]["adrenaline_rush"], 2)
                self.assertTrue(effects["refreshed"]["relentless_endurance"])
                self.assertFalse(effects["time_result"]["interrupted"])
                self.assertEqual(effects["time_result"]["elapsed_seconds"], 8 * 3600)
                self.assertEqual(effects["time_result"]["remaining_seconds"], 0)
                self.assertEqual(rest_response["state"]["character"]["current_hp"], 19)
                self.assertEqual(rest_response["state"]["spellcasting"]["slots"], full_slots)
                self.assertEqual(rest_response["state"]["campaign_time"],
                                 clock.public_time(active.world_state))
                self.assertEqual(rest_response["state"]["pending_event_decisions"], [])

            def reject_new_rest(*args, **kwargs):
                # Recovery and a full new rest charge must precede the failed save.
                assert_recovered(active.character, active.world_state)
                receipt = kwargs["turn_action_receipt"]
                self.assertEqual(receipt["action_id"], new_rest_request["action_id"])
                assert_rest_response(receipt["response"])
                raise CampaignStorageError("test new rest after expired interruption autosave failure")

            with patch.object(events, "_occur", side_effect=AssertionError("Failed rest repeated occurrence")), \
                 patch.object(replay_store, "save_campaign", side_effect=reject_new_rest) as save:
                failed_rest = await http.post(
                    f"/api/game/sessions/{sid}/species-actions", json=new_rest_request,
                )
            self.assertEqual(failed_rest.status_code, 503, failed_rest.text)
            self.assertEqual(save.call_count, 1)
            assert_unfinished(active.character, active.world_state, "RESOLVED")
            self.assertEqual(snapshot(reloaded_record), before_rest)
            self.assertEqual(replay_store.get_campaign(campaign_id), stored_before_rest)
            self.assertIsNone(replay_manager.get_turn_action(reloaded_record, new_rest_request["action_id"]))
            self.assertIsNone(replay_store.get_turn_action(campaign_id, new_rest_request["action_id"]))
            self.assertNotIn(new_rest_request["action_id"], reloaded_record.turn_action_receipts)
            assert_prior_receipts(replay_manager, replay_store, reloaded_record)
            self.assertEqual(replay_store.get_turn_action(campaign_id, request["action_id"]),
                             accepted_receipt)
            self.assertEqual(replay_manager.get_turn_action(reloaded_record, request["action_id"]),
                             accepted_receipt)

            if reopen_failed_rest:
                for reopen_index in range(2 if fail_reopened_rest else 1):
                    failed_owner = active
                    failed_record = reloaded_record
                    failed_manager = replay_manager
                    failed_store = replay_store
                    failed_sid = sid
                    replay_store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
                    replay_manager = SessionManager(session_factory=scene, campaign_store=replay_store)
                    retry_app = v1.create_app(
                        session_manager=replay_manager,
                        ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()),
                    authenticator=FixedAuthenticator(TEST_PLAYER))
                    http = await clients.enter_async_context(httpx.AsyncClient(
                        transport=httpx.ASGITransport(app=retry_app), base_url="http://test",
                    ))
                    with patch.object(events, "_occur", side_effect=AssertionError("Resume repeated occurrence")), \
                         patch.object(failed_owner, "resolve_species_trait_action",
                                      side_effect=AssertionError("Resume used failed rest owner")):
                        resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
                    self.assertEqual(resumed.status_code, 200, resumed.text)
                    sid = resumed.json()["session_id"]
                    self.assertNotEqual(sid, failed_sid)
                    self.assertIsNot(replay_store, failed_store)
                    self.assertIsNot(replay_manager, failed_manager)
                    reloaded_record = replay_manager.get(sid)
                    self.assertIsNot(reloaded_record, failed_record)
                    active = reloaded_record.game_session
                    self.assertIsNot(active, failed_owner)
                    self.assertEqual(snapshot(reloaded_record), before_rest)
                    self.assertEqual(replay_store.get_campaign(campaign_id).history,
                                     stored_before_rest.history)
                    self.assertEqual(replay_store.get_campaign(campaign_id).payload["engine_save"],
                                     before_rest[0])
                    assert_unfinished(active.character, active.world_state, "RESOLVED")
                    self.assertEqual(active.world_state["scheduled_events"], resolved_events)
                    self.assertEqual(active.world_state["combat"], resolved_combat)
                    self.assertEqual(active.world_state["npcs"], resolved_npcs)
                    self.assertEqual(active.world_state["flags"], resolved_flags)
                    self.assertIsNone(replay_store.get_turn_action(campaign_id, new_rest_request["action_id"]))
                    self.assertIsNone(replay_manager.get_turn_action(reloaded_record, new_rest_request["action_id"]))
                    self.assertNotIn(new_rest_request["action_id"], reloaded_record.turn_action_receipts)
                    assert_prior_receipts(replay_manager, replay_store, reloaded_record)
                    self.assertEqual(replay_manager.get_turn_action(reloaded_record, request["action_id"]),
                                     accepted_receipt)
                    self.assertEqual(replay_store.get_turn_action(campaign_id, request["action_id"]),
                                     accepted_receipt)
                    for key in ("character", "spellcasting", "campaign_time", "pending_event_decisions", "combat"):
                        self.assertEqual(resumed.json()["state"][key], serialize_session_state(active)[key])

                    if fail_reopened_rest and reopen_index == 0:
                        # Reject the same rest again using fresh owners, then
                        # reopen once more before allowing any recovery to commit.
                        before_second_failure = snapshot(reloaded_record)
                        stored_before_second_failure = replay_store.get_campaign(campaign_id)
                        with patch.object(events, "_occur",
                                          side_effect=AssertionError("Second failed rest repeated occurrence")), \
                             patch.object(active, "resolve_species_trait_action",
                                          wraps=active.resolve_species_trait_action) as recover, \
                             patch.object(replay_store, "save_campaign", side_effect=reject_new_rest) as save:
                            failed_again = await http.post(
                                f"/api/game/sessions/{sid}/species-actions", json=new_rest_request,
                            )
                        self.assertEqual(failed_again.status_code, 503, failed_again.text)
                        self.assertEqual(recover.call_count, 1)
                        self.assertEqual(save.call_count, 1)
                        assert_unfinished(active.character, active.world_state, "RESOLVED")
                        self.assertEqual(snapshot(reloaded_record), before_second_failure)
                        self.assertEqual(replay_store.get_campaign(campaign_id), stored_before_second_failure)
                        self.assertIsNone(replay_manager.get_turn_action(
                            reloaded_record, new_rest_request["action_id"],
                        ))
                        self.assertIsNone(replay_store.get_turn_action(campaign_id, new_rest_request["action_id"]))
                        self.assertNotIn(new_rest_request["action_id"], reloaded_record.turn_action_receipts)
                        assert_prior_receipts(replay_manager, replay_store, reloaded_record)
                        self.assertEqual(replay_manager.get_turn_action(reloaded_record, request["action_id"]),
                                         accepted_receipt)
                        self.assertEqual(replay_store.get_turn_action(campaign_id, request["action_id"]),
                                         accepted_receipt)

            # The rejected ID remains retryable, without resuming the old rest.
            with patch.object(events, "_occur", side_effect=AssertionError("New rest repeated occurrence")), \
                 patch.object(active, "resolve_species_trait_action",
                              wraps=active.resolve_species_trait_action) as recover, \
                 patch.object(replay_store, "save_campaign", wraps=replay_store.save_campaign) as save:
                completed = await http.post(
                    f"/api/game/sessions/{sid}/species-actions", json=new_rest_request,
                )
            self.assertEqual(completed.status_code, 200, completed.text)
            self.assertEqual(recover.call_count, 1)
            self.assertEqual(save.call_count, 1)
            completed_response = completed.json()
            assert_rest_response(completed_response)
            assert_recovered(active.character, active.world_state)
            self.assertEqual(completed_response["state"]["character"]["current_hp"], 19)
            self.assertEqual(completed_response["state"]["spellcasting"]["slots"], full_slots)
            self.assertEqual(completed_response["state"]["campaign_time"],
                             clock.public_time(active.world_state))
            self.assertEqual(completed_response["state"]["pending_event_decisions"], [])
            recovered_save = replay_store.get_campaign(campaign_id)
            self.assertEqual(len(recovered_save.history), len(stored_before_rest.history) + 1)
            self.assertEqual(recovered_save.history[:-1], stored_before_rest.history)
            self.assertEqual(recovered_save.payload["engine_save"], active.serialize_game_state())
            assert_recovered(recovered_save.payload["engine_save"]["player"],
                             recovered_save.payload["engine_save"]["world_state"])
            self.assertEqual(active.rng.getstate(), before_rest[1])
            self.assertEqual(reloaded_record.combat_history, before_rest[5])
            recovery_receipt = copy.deepcopy(
                replay_store.get_turn_action(campaign_id, new_rest_request["action_id"]),
            )
            self.assertEqual(recovery_receipt["response"], completed_response)
            self.assertEqual(replay_manager.get_turn_action(
                reloaded_record, new_rest_request["action_id"]), recovery_receipt)
            assert_prior_receipts(replay_manager, replay_store, reloaded_record)
            self.assertEqual(replay_store.get_turn_action(campaign_id, request["action_id"]),
                             accepted_receipt)

            replay_before = snapshot(reloaded_record)
            with patch.object(active, "resolve_species_trait_action",
                              side_effect=AssertionError("New rest replay repeated recovery")), \
                 patch.object(events, "_occur", side_effect=AssertionError("New rest replay repeated occurrence")), \
                 patch.object(replay_manager, "autosave_turn",
                              side_effect=AssertionError("New rest replay wrote history")):
                replayed = await http.post(
                    f"/api/game/sessions/{sid}/species-actions", json=new_rest_request,
                )
            self.assertEqual(replayed.status_code, 200, replayed.text)
            self.assertEqual(replayed.json(), completed_response)
            assert_recovered(active.character, active.world_state)
            self.assertEqual(snapshot(reloaded_record), replay_before)
            self.assertEqual(replay_store.get_campaign(campaign_id), recovered_save)
            self.assertEqual(replay_store.get_turn_action(campaign_id, new_rest_request["action_id"]),
                             recovery_receipt)
            self.assertEqual(replay_manager.get_turn_action(
                reloaded_record, new_rest_request["action_id"]), recovery_receipt)
            assert_prior_receipts(replay_manager, replay_store, reloaded_record)

            # Old output remains depleted, but neither old receipt may roll back
            # the newer recovery, consume RNG, write history, or repeat effects.
            for endpoint, old_request, old_response in (
                ("species-actions", rest_request, interrupted.json()),
                ("turn", request, response),
            ):
                replay_before = snapshot(reloaded_record)
                stored_before = replay_store.get_campaign(campaign_id)
                with patch.object(active, "run_player_turn", side_effect=AssertionError("Old receipt ran turn")), \
                     patch.object(active, "resolve_species_trait_action",
                                  side_effect=AssertionError("Old receipt ran rest")), \
                     patch.object(events, "_occur", side_effect=AssertionError("Old receipt repeated effects")), \
                     patch.object(replay_manager, "autosave_turn",
                                  side_effect=AssertionError("Old receipt wrote history")):
                    replayed = await http.post(
                        f"/api/game/sessions/{sid}/{endpoint}", json=old_request,
                    )
                self.assertEqual(replayed.status_code, 200, replayed.text)
                self.assertEqual(replayed.json(), {**old_response, "session_id": sid})
                self.assertEqual(replayed.json()["state"]["character"]["current_hp"], 7)
                self.assertEqual(replayed.json()["state"]["spellcasting"]["slots"], {"1": 0})
                assert_recovered(active.character, active.world_state)
                self.assertEqual(snapshot(reloaded_record), replay_before)
                self.assertEqual(replay_store.get_campaign(campaign_id), stored_before)
                assert_prior_receipts(replay_manager, replay_store, reloaded_record)
                self.assertEqual(replay_store.get_turn_action(campaign_id, request["action_id"]),
                                 accepted_receipt)
                self.assertEqual(replay_manager.get_turn_action(reloaded_record, request["action_id"]),
                                 accepted_receipt)
                self.assertEqual(replay_store.get_turn_action(campaign_id, new_rest_request["action_id"]),
                                 recovery_receipt)
                self.assertEqual(replay_manager.get_turn_action(
                    reloaded_record, new_rest_request["action_id"]), recovery_receipt)
                for key in ("character", "spellcasting", "campaign_time", "pending_event_decisions", "combat"):
                    self.assertEqual(serialize_session_state(active)[key], completed_response["state"][key])

        if reopen_failed_rest:
            recovered_owner = active
            recovered_record = reloaded_record
            recovered_snapshot = snapshot(recovered_record)
            recovered_sid = sid
            final_store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
            final_manager = SessionManager(session_factory=scene, campaign_store=final_store)
            final_app = v1.create_app(
                session_manager=final_manager,
                ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()),
            authenticator=FixedAuthenticator(TEST_PLAYER))
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=final_app),
                                         base_url="http://test") as http:
                with patch.object(events, "_occur", side_effect=AssertionError("Final resume repeated occurrence")):
                    resumed = await http.post(f"/api/game/campaigns/{campaign_id}/resume")
                self.assertEqual(resumed.status_code, 200, resumed.text)
                sid = resumed.json()["session_id"]
                self.assertNotEqual(sid, recovered_sid)
                final_record = final_manager.get(sid)
                active = final_record.game_session
                self.assertIsNot(active, recovered_owner)
                self.assertEqual(snapshot(final_record), recovered_snapshot)
                self.assertEqual(final_store.get_campaign(campaign_id).history, recovered_save.history)
                assert_recovered(active.character, active.world_state)
                assert_prior_receipts(final_manager, final_store, final_record)
                self.assertEqual(final_manager.get_turn_action(final_record, request["action_id"]),
                                 accepted_receipt)
                self.assertEqual(final_store.get_turn_action(campaign_id, new_rest_request["action_id"]),
                                 recovery_receipt)
                self.assertEqual(final_manager.get_turn_action(final_record, new_rest_request["action_id"]),
                                 recovery_receipt)
                final_before = snapshot(final_record)
                stored_before = final_store.get_campaign(campaign_id)
                with patch.object(active, "resolve_species_trait_action",
                                  side_effect=AssertionError("Reopened replay repeated recovery")), \
                     patch.object(active, "advance_campaign_time",
                                  side_effect=AssertionError("Reopened replay charged time")), \
                     patch.object(active.rng, "randint",
                                  side_effect=AssertionError("Reopened replay rolled dice")), \
                     patch.object(events, "_occur",
                                  side_effect=AssertionError("Reopened replay repeated occurrence")), \
                     patch.object(final_manager, "autosave_turn",
                                  side_effect=AssertionError("Reopened replay wrote history")), \
                     patch.object(final_store, "save_campaign",
                                  side_effect=AssertionError("Reopened replay saved campaign")):
                    replayed = await http.post(
                        f"/api/game/sessions/{sid}/species-actions", json=new_rest_request,
                    )
                self.assertEqual(replayed.status_code, 200, replayed.text)
                self.assertEqual(replayed.json(), {**completed_response, "session_id": sid})
                assert_recovered(active.character, active.world_state)
                self.assertEqual(snapshot(final_record), final_before)
                self.assertEqual(final_store.get_campaign(campaign_id), stored_before)
                self.assertEqual(final_store.get_turn_action(campaign_id, new_rest_request["action_id"]),
                                 recovery_receipt)
                self.assertEqual(final_manager.get_turn_action(final_record, new_rest_request["action_id"]),
                                 recovery_receipt)
                assert_prior_receipts(final_manager, final_store, final_record)

    async def prepare_return(self):
        """Persist an outward midpoint encounter and the upcoming return stop."""
        record = self.manager.get(self.sid)
        session = record.game_session
        session.world_state["flags"]["pending_destination"] = "forest"
        with patch.object(session.rng, "randint", side_effect=[1, 1, 1]) as dice:
            outward = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json={
                "message": "Ormana gidiyorum.", "action_id": str(uuid4()),
            })
        self.assertEqual(outward.status_code, 200, outward.text)
        self.assertEqual(dice.call_count, 3)
        self.assertEqual(session.world_state["campaign_time"]["elapsed_seconds"], 300)
        self.assertEqual(session.world_state["journey"]["status"], "INTERRUPTED")
        self.assertEqual(session.world_state["flags"]["pending_destination"], "forest")
        event(session, "saved-return-stop", 360, 400, behavior="INTERRUPTIVE",
              requires_decision=True, route_destination="tavern",
              summary="Dönüş yolunda bir yolcu var.", effects=[flag("saved-return-stop")])
        self.manager.save_campaign(self.created["campaign_id"])
        return record

    def assert_pending_return(self, session):
        world = session.world_state
        journey = world["journey"]
        self.assertTrue(journey["returning"])
        self.assertEqual(journey["destination"], "tavern")
        self.assertEqual(journey["status"], "INTERRUPTED")
        self.assertEqual(journey["stages"], [300])
        self.assertEqual(journey["stage_index"], 0)
        self.assertEqual(journey["stage_spent_seconds"], 60)
        self.assertEqual(sum(journey["stages"][journey["stage_index"]:]) -
                         journey["stage_spent_seconds"], 240)
        self.assertTrue(journey["stage_checked"])
        self.assertEqual(world["location"], "tavern")
        # The selected goal stays pending until arrival, even while retracing.
        self.assertEqual(world["flags"]["pending_destination"], "forest")
        self.assertEqual(world["campaign_time"]["elapsed_seconds"], 360)
        pending = events.pending_events(world)
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0]["event_id"], "saved-return-stop")
        self.assertEqual(pending[0]["decision_status"], "PENDING")
        self.assertTrue(world["flags"]["scheduled:saved-return-stop"])
        self.assertEqual(pending[0]["canonical_result"]["effects_applied"], 1)

    async def assert_return_replay(self, http, manager, sid, request, response):
        """A replay may replace only the transport session ID after a restart."""
        record = manager.get(sid)
        session = record.game_session
        saved = copy.deepcopy(session.serialize_game_state())
        rng = session.rng.getstate()
        journal = copy.deepcopy(record.journal)
        stored = self.store.get_campaign(self.created["campaign_id"])
        receipt = copy.deepcopy(manager.get_turn_action(record, request["action_id"]))
        self.assertEqual(receipt["response"], response)
        with patch.object(session, "run_player_turn", side_effect=AssertionError("Replay ran the engine")), \
             patch.object(session.rng, "randint", side_effect=AssertionError("Replay rolled travel dice")), \
             patch.object(manager, "autosave_turn", side_effect=AssertionError("Replay saved another turn")):
            replay = await http.post(f"/api/game/sessions/{sid}/turn", json=request)
        self.assertEqual(replay.status_code, 200, replay.text)
        self.assertEqual(replay.json(), {**response, "session_id": sid})
        self.assertEqual(session.serialize_game_state(), saved)
        self.assertEqual(session.rng.getstate(), rng)
        self.assertEqual(record.journal, journal)
        self.assertEqual(self.store.get_campaign(self.created["campaign_id"]), stored)
        self.assertEqual(manager.get_turn_action(record, request["action_id"]), receipt)

    async def assert_reloaded_return(self, request, response, saved_session):
        """Use a fresh store, manager and in-process API, never the live service."""
        store = CampaignStore(self.store.path, bound_principal=TEST_PLAYER)
        manager = SessionManager(session_factory=scene, campaign_store=store)
        app = v1.create_app(session_manager=manager,
                            ollama_adapter=v1.AuthenticatedOllamaAdapter(v1.NoModel()), authenticator=FixedAuthenticator(TEST_PLAYER))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test") as http:
            resumed = await http.post(f"/api/game/campaigns/{self.created['campaign_id']}/resume")
            self.assertEqual(resumed.status_code, 200, resumed.text)
            sid = resumed.json()["session_id"]
            restored = manager.get(sid).game_session
            self.assertIsNot(restored, saved_session)
            self.assert_pending_return(restored)
            for key in ("journey", "campaign_time", "scheduled_events", "flags"):
                self.assertEqual(restored.world_state[key], saved_session.world_state[key])
            self.assertEqual(resumed.json()["state"]["journey"], response["state"]["journey"])
            self.assertEqual(resumed.json()["state"]["pending_event_decisions"],
                             response["state"]["pending_event_decisions"])
            await self.assert_return_replay(http, manager, sid, request, response)
            with patch.object(restored.rng, "randint", side_effect=AssertionError("Return rerolled traversed road")):
                decision = await http.post(f"/api/game/sessions/{sid}/turn", json={
                    "message": "Devam etmeyi seçiyorum.", "action_id": str(uuid4()),
                })
                self.assertEqual(decision.status_code, 200, decision.text)
                self.assertEqual(restored.world_state["campaign_time"]["elapsed_seconds"], 360)
                self.assertEqual(restored.world_state["journey"]["stage_spent_seconds"], 60)
                self.assertEqual(restored.world_state["scheduled_events"][0]["decision_status"], "RESOLVED")
                completed = await http.post(f"/api/game/sessions/{sid}/turn", json={
                    "message": "Yolculuğa devam ediyorum.", "action_id": str(uuid4()),
                })
                self.assertEqual(completed.status_code, 200, completed.text)
            self.assertEqual(restored.world_state["campaign_time"]["elapsed_seconds"], 600)
            self.assertEqual(restored.world_state["journey"]["status"], "ARRIVED")
            self.assertEqual(restored.world_state["location"], "tavern")
            self.assertIsNone(restored.world_state["flags"]["pending_destination"])
            self.assertIsNone(completed.json()["state"]["journey"])
            # Even an old return receipt after arrival must not restore its old state.
            await self.assert_return_replay(http, manager, sid, request, response)

    async def test_interrupted_return_save_resume_and_action_replay_charge_once(self):
        record = await self.prepare_return()
        session = record.game_session
        rng = session.rng.getstate()
        request = {"message": "Geri dönüyorum.", "action_id": str(uuid4())}
        with patch.object(session.rng, "randint", side_effect=AssertionError("Return must not roll travel dice")):
            first = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=request)
        self.assertEqual(first.status_code, 200, first.text)
        self.assert_pending_return(session)
        self.assertEqual(session.rng.getstate(), rng)
        await self.assert_return_replay(self.http, self.manager, self.sid, request, first.json())
        # An explicit save must preserve the autosaved response receipt.
        self.manager.save_campaign(self.created["campaign_id"])
        await self.assert_reloaded_return(request, first.json(), session)

    @expects_error_logs({"Campaign autosave failed": 1})
    async def test_interrupted_return_failed_autosave_rolls_back_before_retry_and_reload(self):
        record = await self.prepare_return()
        session = record.game_session
        before = copy.deepcopy(session.serialize_game_state())
        rng = session.rng.getstate()
        messages = copy.deepcopy(session.messages)
        journal = copy.deepcopy(record.journal)
        memory = copy.deepcopy(record.narrative_memory)
        stored = self.store.get_campaign(self.created["campaign_id"])
        request = {"message": "Geri dönüyorum.", "action_id": str(uuid4())}

        def reject_interrupted_return(*args, **kwargs):
            # Prove the failure happens after the return advances, not at an early gate.
            self.assert_pending_return(session)
            self.assertEqual(kwargs["turn_action_receipt"]["action_id"], request["action_id"])
            raise CampaignStorageError("test return autosave failure")

        with patch.object(session.rng, "randint", side_effect=AssertionError("Return must not roll travel dice")), \
             patch.object(self.store, "save_campaign", side_effect=reject_interrupted_return) as save:
            failed = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=request)
        self.assertEqual(save.call_count, 1)
        self.assertEqual(failed.status_code, 503, failed.text)
        self.assertEqual(session.serialize_game_state(), before)
        self.assertEqual(session.rng.getstate(), rng)
        self.assertEqual(session.messages, messages)
        self.assertEqual(record.journal, journal)
        self.assertEqual(record.narrative_memory, memory)
        self.assertEqual(self.store.get_campaign(self.created["campaign_id"]), stored)
        self.assertIsNone(self.manager.get_turn_action(record, request["action_id"]))
        with patch.object(session.rng, "randint", side_effect=AssertionError("Retry must not roll travel dice")):
            retried = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json=request)
        self.assertEqual(retried.status_code, 200, retried.text)
        self.assert_pending_return(session)
        self.assertEqual(len(self.store.get_campaign(self.created["campaign_id"]).history),
                         len(stored.history) + 1)
        await self.assert_return_replay(self.http, self.manager, self.sid, request, retried.json())
        await self.assert_reloaded_return(request, retried.json(), session)

    async def test_event_combat_handoff_uses_public_combat_contract(self):
        session = self.manager.get(self.sid).game_session
        npc = session.create_npc_from_ai({"name": "Rakip", "role": "Muhafız", "location": "tavern"})
        event(session, "combat-handoff", behavior="INTERRUPTIVE", requires_decision=True,
              combat_npc_id=npc["id"], summary="Rakip karşılaşması.")
        path = f"/api/game/sessions/{self.sid}/turn"
        first = await self.http.post(path, json={"message": "1 saat araştırıyorum.", "action_id": str(uuid4())})
        self.assertEqual(first.status_code, 200, first.text)
        self.assertTrue(first.json()["state"]["pending_event_decisions"][0]["can_fight"])
        action = str(uuid4())
        command = {"message": "Savaşmayı seçiyorum.", "action_id": action}
        fight = await self.http.post(path, json=command)
        self.assertEqual(fight.status_code, 200, fight.text)
        self.assertTrue(fight.json()["state"]["combat"]["active"])
        replay = await self.http.post(path, json=command)
        self.assertEqual(replay.json(), fight.json())
        session.end_combat("test")
        self.assertFalse(events.public_pending(session.world_state)[0]["in_combat"])

    async def test_pending_task_receipt_lost_response_and_restart_are_atomic(self):
        session = self.manager.get(self.sid).game_session
        session.world_state["locations"]["tavern"]["search_duration_seconds"] = 3600
        event(session, "pending", 1440, 1500, behavior="INTERRUPTIVE", requires_decision=True,
              summary="Karar.", effects=[flag("pending")])
        action = str(uuid4())
        request = {"message": "1 saat araştırıyorum.", "action_id": action}
        path = f"/api/game/sessions/{self.sid}/turn"
        first = await self.http.post(path, json=request)
        self.assertEqual(first.status_code, 200, first.text)
        self.assertEqual(first.json()["state"]["campaign_time"]["minute"], 24)
        self.assertEqual(first.json()["state"]["pending_event_decisions"][0]["summary"], "Karar.")
        repeated = await self.http.post(path, json=request)
        self.assertEqual(first.json(), repeated.json())
        manager = SessionManager(session_factory=scene, campaign_store=CampaignStore(self.store.path, bound_principal=TEST_PLAYER))
        _, record, _, _, _ = manager.resume_campaign(self.created["campaign_id"])
        self.assertEqual(record.game_session.world_state["active_task"]["spent_seconds"], 1440)
        self.assertEqual(events.pending_events(record.game_session.world_state)[0]["decision_status"], "PENDING")
        self.assertEqual(manager.get_turn_action(record, action)["response"], first.json())
        conflict = await self.http.post(path, json={**request, "message": "2 saat araştırıyorum."})
        self.assertEqual(conflict.status_code, 409)

    @expects_error_logs({"Campaign autosave failed": 1})
    async def test_failed_save_rolls_back_time_event_progress_rng_and_receipt(self):
        record = self.manager.get(self.sid)
        session = record.game_session
        event(session, "atomic", 120, 180, behavior="INTERRUPTIVE", requires_decision=True,
              summary="Karar.", effects=[flag("atomic")])
        before = copy.deepcopy(session.world_state)
        rng = session.rng.getstate()
        journal = copy.deepcopy(record.journal)
        action = str(uuid4())
        with patch.object(self.store, "save_campaign", side_effect=CampaignStorageError("test")):
            response = await self.http.post(f"/api/game/sessions/{self.sid}/turn",
                                           json={"message": "1 saat araştırıyorum.", "action_id": action})
        self.assertGreaterEqual(response.status_code, 400)
        self.assertEqual(session.world_state, before)
        self.assertEqual(session.rng.getstate(), rng)
        self.assertEqual(record.journal, journal)
        self.assertIsNone(self.manager.get_turn_action(record, action))
        response = await self.http.post(f"/api/game/sessions/{self.sid}/turn",
                                       json={"message": "1 saat araştırıyorum.", "action_id": action})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(session.world_state["active_task"]["spent_seconds"], 120)


if __name__ == "__main__":
    unittest.main()
