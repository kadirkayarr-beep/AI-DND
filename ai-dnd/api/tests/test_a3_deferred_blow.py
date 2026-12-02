"""D-618/D-604 (wave 3, A3): a blow said for later, or only as an if, is not an attack request.

The request check runs before the reading, so it must not take such a line for a blow and refuse it
(400 invalid_attack_state when the person has no armour class). Fixed town seed; only the Ollama client is scripted.
"""

from __future__ import annotations

import os
import unittest
import uuid
from unittest.mock import patch

import front_proposal
import game
import equipment_economy
from api.tests import test_campaign_api as fixtures
from api.tests.test_front_proposal import FrontTable
from api.tests.test_species_traits import make_session
from api.tests.town_seed import fixed_town


class ABlowForLaterIsNotAnAttackRequest(unittest.IsolatedAsyncioTestCase):
    # Only the set-up of the shared front table, not its own tests.
    asyncSetUp = FrontTable.asyncSetUp
    asyncTearDown = FrontTable.asyncTearDown
    campaign_with_npc = FrontTable.campaign_with_npc
    open_job = FrontTable.open_job
    begin = FrontTable.begin

    async def table(self, armour_class):
        with fixed_town(self, 10921):
            await self.begin()
        if armour_class is None:
            self.npc.pop("armor_class", None)
            self.npc.pop("ac", None)
        else:
            self.npc["armor_class"] = armour_class
        equipment_economy.grant_named_item(self.world, "Bira")
        self.beer = next(row["id"] for row in front_proposal._bag(self.world) if row["name"] == "Bira")

    async def post(self, line):
        return await self.http.post(self.turn_url, json={"message": line, "action_id": str(uuid.uuid4())})

    async def test_d618_a_later_blow_and_a_beer_now_is_played_with_no_armour_class(self):
        await self.table(None)
        self.client.front = {"kind": "consume", "item_id": self.beer, "timing": "now",
                             "strike_to": self.npc["id"], "strike_timing": "later"}
        response = await self.post("yarın ona vuracağım ama şimdi biramı içiyorum")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertFalse((self.world.get("combat") or {}).get("active"))

    async def test_d604_an_if_blow_is_played_with_and_without_armour_class(self):
        for armour_class in (None, 12):
            with self.subTest(armour_class=armour_class):
                await self.table(armour_class)
                response = await self.post("Eğer Marek bana kızarsa ona vurabilirim.")
                self.assertEqual(response.status_code, 200, response.text)
                self.assertFalse((self.world.get("combat") or {}).get("active"))

    async def test_a_blow_said_now_on_a_person_with_no_armour_class_is_still_refused(self):
        await self.table(None)
        self.client.front = {"kind": "attempt", "timing": "now", "strike_to": self.npc["id"], "strike_timing": "now"}
        response = await self.post("Marek'e vuruyorum")
        self.assertEqual(response.status_code, 400, response.text)
        self.assertEqual(response.json()["detail"]["code"], "invalid_attack_state")


class ALockedInnAnswerWritesItsFocusWithTheReadingOff(unittest.IsolatedAsyncioTestCase):
    """D-625: reading off, say mode, the person answers by speech: the locked inn they told is still the focus."""
    asyncSetUp = fixtures.CampaignApiTests.asyncSetUp
    asyncTearDown = fixtures.CampaignApiTests.asyncTearDown
    post_scene_turn = fixtures.CampaignApiTests.post_scene_turn

    async def test_say_mode_inn_answer_writes_the_locked_door_focus(self):
        with patch.dict(os.environ, {front_proposal.FLAG: "0"}):
            city_id, _, session, turn_url, _, door = await fixtures.create_city_with_locked_tavern(self)
            marek = {"id": "npc_marek_inn", "name": "Marek", "role": "keeper", "location": city_id, "personality": "",
                     "appearance": "", "relationship": "neutral", "knowledge": [], "memory": [],
                     "combat_status": "active", "current_hp": 12, "status": "active"}
            session.world_state.setdefault("npcs", []).append(marek)
            client = fixtures.CapturingConversationContextClient()
            client.conversation_replies = [{"narration": "Han var ama kapısı kilitli; şimdilik kimseyi almıyorlar."}]
            response = await self.post_scene_turn(turn_url, client, {
                "message": "Buralarda han var mı Marek?", "action_id": str(uuid.uuid4()),
                "interaction_mode": "say", "target_id": marek["id"]})
            self.assertEqual(response.status_code, 200, response.text)
            self.assertIn("kilitli", response.json()["narration"].casefold())
            focus = session.world_state.get("interaction_adventure_v1", {}).get("conversation_focus")
            self.assertIsInstance(focus, dict)
            self.assertEqual(focus["subject_id"], door["id"])
            self.assertEqual(focus["epistemic"], "owner_verified")


class AStockLineNeverAnswersAPerson(unittest.TestCase):
    """D-656, D-635: unit pins for the two stock-line doors (the end-to-end route no longer reaches them)."""

    STOCK = "Sesin boşluğa karışıyor; kimse yanıt vermiyor."

    def setUp(self):
        self.session = make_session("Human", level=3)
        self.npc = {"id": "npc_marek", "name": "Marek", "role": "resident", "combat_status": "active"}
        for target, value in (("_session", self.session), ("_conversation_npcs", [self.npc])):
            patcher = patch.object(game, target, side_effect=None, return_value=value)
            patcher.start()
            self.addCleanup(patcher.stop)
        game._stock(self.STOCK)

    def test_d656_a_stock_text_is_swapped_for_the_persons_own_line_in_speech(self):
        from game_parts import dialogue
        for speech, swapped in ((True, True), (False, False)):
            with self.subTest(speech=speech):
                after = dialogue._speech_after_check(
                    self.STOCK, world_state=self.session.world_state, npc_target=self.npc, player_input="nasılsın?",
                    action_result={}, experimental_npc_dialogue=speech, experimental_unverified_claim=False,
                    narration_source="qwen", python_town_response=None)
                self.assertIs(after["stock_swapped"], swapped)
                self.assertEqual(after["text"] == self.STOCK, not swapped)

    def test_d635_a_stock_line_after_a_decision_is_the_persons_fallback_and_nothing_is_undone(self):
        from game_parts import turn_front
        calls = patch("api.ollama_adapter.model_calls_left", return_value=True)  # a call is left: only the decision stops a re-run
        calls.start()
        self.addCleanup(calls.stop)
        self.session.thread_wrote = True  # the accept or decline was written this turn
        restore = patch.object(self.session, "_restore_runtime_snapshot")
        undone = restore.start()
        self.addCleanup(restore.stop)
        result = {"narration": self.STOCK, "action_result": {"npc_id": self.npc["id"]}}
        answered = turn_front._person_answers_stock(result, "kabul ediyorum", [], self.npc["id"], None, "a1", "s1", object())
        undone.assert_not_called()  # a decision stays: the turn is not run again
        self.assertNotIn(self.STOCK, answered["narration"])
        self.assertTrue(answered["narration"].strip())
