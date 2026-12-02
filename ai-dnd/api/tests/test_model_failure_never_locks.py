"""A bad model reply must never lock a campaign.

Real FastAPI app, real adapter, real engine, real SQLite store; only the Ollama client is scripted. It answers every
call well unless a test arms one fault on one kind of call. The first failing shape comes from a real 20-turn play run:
the classifier repeated one id until the token cap, the turn answered 503 and every later turn of the campaign 409.
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import uuid

import httpx
import ollama

import front_proposal
import game
import interaction_adventure
from api.auth import FixedAuthenticator
from api.identity_suggestion import IdentitySuggestionService
from api.main import create_app
from api.ollama_adapter import AuthenticatedOllamaAdapter
from api.persistence.campaign_store import CampaignStore
from api.tests import test_carius_fifth_play as carius
from api.tests import test_front_proposal as front_tests
from api.tests.auth_fixture import TEST_PLAYER
from api.tests.journeys.runner import call_kind
from api.tests.town_seed import fixed_town, seeded_manager
from api.tests.town_seed import default_town

TOWN_SEED = 8310

START = {"campaign_start": {
    "setting_id": "forgotten_realms",
    "region_pack_id": "fr:pack:the_north:neverwinter:v1",
    "region_id": "fr:region:the_north",
    "starting_location_id": "fr:city:neverwinter",
}}
LOOPING_CLASSIFIER_REPLY = (
    '{"intent": "dialogue", "action": "interact", "target": {"type": "none", "reference": ""}, '
    '"completion": "unclear", "confidence": 0.9, "interaction": {"operation": "information", '
    '"quote": "Buralarda koruma arayan bir soylu biliyor musun?", "thread_id": null, "evidence_id": null, '
    '"conversation": {"addressee_id": "npc_002", "candidate_evidence_ids": ["npc_002_appearance'
    + "_001" * 300
)
SPEECH_TURN = "Yakınımdaki birine yaklaşıyorum. Selamlar, ismin nedir?"
CLASSIFIER_TURN = "Yerdeki taşı alıp duvara fırlatıyorum."
GROUNDED_TURN = "İçeri girip tezgâha geçiyorum, bir bira istiyorum."
FREE_TURN = "Çevremi gözlemliyorum."
CALLS = (
    ("classifier", CLASSIFIER_TURN),
    ("grounded_classifier", GROUNDED_TURN),
    ("speech", SPEECH_TURN),
    ("narration", CLASSIFIER_TURN),
)
FAULTS = (
    ("truncated", '{"spoken_text": "' + "_001" * 300),
    ("garbage", "bu bir json degil"),
    ("empty", ""),
    ("timeout", TimeoutError("slow")),
    ("connection", ConnectionError("gone")),
)


def kind_of(schema):
    keys = set((schema or {}).get("properties", {})) if isinstance(schema, dict) else set()
    if "spoken_text" in keys:
        return "speech"
    if "narration" in keys:
        return "narration"
    if "steps" in keys:
        return "grounded_classifier"
    if "intent" in keys:
        return "classifier"
    return "other"


class ScriptedModel:
    """Answers every call well; `fault` (kind, reply-or-exception, times) overrides calls of one kind."""

    def __init__(self):
        self.kinds = []
        self.calls = []
        self.fault = None
        self.also = None

    def list(self):
        return {"models": [{"model": "qwen3:8b"}]}

    def arm(self, kind, reply, times=1):
        self.fault = [kind, reply, times]

    def chat(self, *_args, **kwargs):
        kind = kind_of(kwargs.get("format"))
        self.kinds.append(kind)
        self.calls.append(kwargs)
        if self.fault is not None and self.fault[0] == kind and self.fault[2] > 0:
            self.fault[2] -= 1
            if isinstance(self.fault[1], Exception):
                raise self.fault[1]
            return {"message": {"content": self.fault[1]}, "done_reason": "length"}
        if self.also is not None and self.also[0] == kind:
            raise self.also[1]
        return {"message": {"content": json.dumps(self.good(kind), ensure_ascii=False)}, "done_reason": "stop"}

    @staticmethod
    def good(kind):
        if kind == "speech":
            return {"spoken_text": "Selam, yabancı.", "stage_direction": ""}
        if kind == "narration":
            return {"narration": "Sokak akmaya devam ediyor.", "world_updates": {}, "lore_claims": []}
        if kind == "grounded_classifier":
            return {"steps": []}
        return {"intent": "narrative", "action": "narrative", "target": {"type": "none", "reference": ""},
                "completion": "unclear", "confidence": 0.5,
                "interaction": {"operation": "none", "quote": ""}}


class PlayFixture(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.store = CampaignStore(
            Path(self.temporary_directory.name) / "campaigns.sqlite3", bound_principal=TEST_PLAYER,
        )
        self.model = ScriptedModel()
        self.manager = seeded_manager(campaign_store=self.store)
        adapter = AuthenticatedOllamaAdapter(self.model)
        self.enterContext(adapter.engine_binding())
        self.http = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=create_app(
                session_manager=self.manager, ollama_adapter=adapter, authenticator=FixedAuthenticator(TEST_PLAYER),
            )),
            base_url="http://testserver",
        )
        self.addAsyncCleanup(self.http.aclose)
        with default_town(self, TOWN_SEED):
            created = await self.http.post("/api/game/campaigns", json=START)
        self.assertEqual(created.status_code, 200, created.text)
        self.campaign_id = created.json()["campaign_id"]
        self.session_id = created.json()["session_id"]

    def body(self, text):
        return {"message": text, "action_id": str(uuid.uuid4())}

    def turn(self, body):
        return self.http.post(f"/api/game/sessions/{self.session_id}/turn", json=body)

    def saved(self):
        return self.store.get_campaign(self.campaign_id)


class ClassifierCallIsSmall(PlayFixture):
    async def test_a_real_turn_sends_a_closed_list_and_a_low_token_cap(self):
        await self.turn(self.body(CLASSIFIER_TURN))
        call = next(entry for entry in self.model.calls if kind_of(entry.get("format")) == "classifier")
        if front_proposal.enabled():
            # Flag on, the front reading is the turn's one classifier call: no conversation list to loop on (no
            # $defs), and the reading's own cap (D-240: 700); the old classifier is not asked again.
            self.assertEqual(call_kind(call["format"]), "front")
            self.assertNotIn("$defs", call["format"])
            # D-407: the reading's schema carries no evidence-id array at all (so none unbounded to loop on).
            self.assertNotIn("candidate_evidence_ids", json.dumps(call["format"]))
            self.assertEqual(call["options"]["num_predict"], 700)
            self.assertEqual(self.model.kinds, ["classifier", "narration"])
            return
        field = call["format"]["$defs"]["ConversationProposal"]["properties"]["candidate_evidence_ids"]
        self.assertEqual(field["maxItems"], 0)
        self.assertLessEqual(call["options"]["num_predict"], 400, "a normal reply is under 150 tokens")


class RunSixReproduction(PlayFixture):
    """The owner saw this question answer 503 twice in real play; it must answer in the story."""

    async def asyncSetUp(self):
        # D-075: a fixed town. Seed 1 has a bakery ("fırın"), which "birine" once walked the player to.
        with fixed_town(self, 1):
            await super().asyncSetUp()

    async def test_a_runaway_reply_with_a_person_being_spoken_to_becomes_speech_to_them(self):
        await self.turn(self.body(SPEECH_TURN))
        self.model.kinds.clear()
        self.model.arm("classifier", LOOPING_CLASSIFIER_REPLY)
        answered = await self.turn(self.body("Buralarda koruma arayan bir soylu biliyor musun?"))
        self.assertEqual(answered.status_code, 200, answered.text)
        self.assertEqual(self.model.kinds, ["classifier", "speech"])
        self.assertIn("Selam, yabancı.", answered.json()["narration"])
        following = await self.turn(self.body(FREE_TURN))
        self.assertEqual(following.status_code, 200, following.text)

    async def test_a_runaway_reply_with_nobody_spoken_to_is_a_free_attempt(self):
        self.model.arm("classifier", LOOPING_CLASSIFIER_REPLY)
        answered = await self.turn(self.body(CLASSIFIER_TURN))
        self.assertEqual(answered.status_code, 200, answered.text)
        self.assertEqual(self.model.kinds, ["classifier", "narration"])
        self.assertIn("Sokak akmaya devam ediyor.", answered.json()["narration"])
        self.assertEqual(len(self.saved().history), 1)

    async def test_a_closed_but_cut_reply_grants_nothing(self):
        # The brace closes, so the text parses, but the model stopped at its cap.
        cut = json.dumps({"intent": "attack", "action": "attack", "target": {"type": "none", "reference": ""}})
        self.model.arm("classifier", cut)
        live = self.manager.get(self.session_id).game_session
        answered = await self.turn(self.body(CLASSIFIER_TURN))
        self.assertEqual(answered.status_code, 200, answered.text)
        self.assertEqual(self.model.kinds, ["classifier", "narration"])
        self.assertFalse(live.world_state["combat"]["active"])

    async def test_a_dead_narrator_after_a_lost_reading_still_answers_once(self):
        self.model.arm("classifier", LOOPING_CLASSIFIER_REPLY)
        self.model.also = ("narration", ConnectionError("gone"))
        body = self.body(CLASSIFIER_TURN)
        answered = await self.turn(body)
        self.assertEqual(answered.status_code, 200, answered.text)
        self.assertTrue(answered.json()["narration"].strip())
        self.assertEqual(len(self.saved().history), 1)
        self.assertEqual((await self.turn(body)).json(), answered.json())

    async def test_a_lost_reading_on_an_outage_still_rolls_back_whole(self):
        live = self.manager.get(self.session_id).game_session
        before = (len(self.saved().history), self.saved().payload["engine_save"], live.serialize_game_state())
        self.model.arm("classifier", ConnectionError("gone"))
        failed = await self.turn(self.body(CLASSIFIER_TURN))
        self.assertEqual(failed.status_code, 503, failed.text)
        self.assertEqual(len(self.saved().history), before[0])
        self.assertEqual(self.saved().payload["engine_save"], before[1])
        self.assertEqual(live.serialize_game_state(), before[2])


class EveryModelCallFailsSoftly(PlayFixture):
    """Each model call, each way it can go wrong, through the real route."""

    async def fresh_campaign(self):
        with default_town(self, TOWN_SEED):
            created = await self.http.post("/api/game/campaigns", json=START)
        self.assertEqual(created.status_code, 200, created.text)
        self.campaign_id = created.json()["campaign_id"]
        self.session_id = created.json()["session_id"]

    def assert_natural(self, response):
        detail = response.json()["detail"]
        self.assertIs(detail.get("not_applied"), True, response.text)
        self.assertRegex(detail["message"], r"[ığüşöçİ]", "the player reads Turkish")
        self.assertNotRegex(
            detail["message"].casefold(),
            r"ollama|model|intent|json|api|server|sunucu|parsing|commit|npc|yapay",
            "the player never reads machinery",
        )
        self.assertLess(len(detail["message"]), 120, "short")

    async def assert_untouched(self, before_history, before_engine, before_live):
        saved = self.saved()
        self.assertEqual(len(saved.history), before_history)
        self.assertEqual(saved.payload["engine_save"], before_engine)
        self.assertEqual(self.manager.get(self.session_id).game_session.serialize_game_state(), before_live)
        unresolved = await self.http.get(f"/api/game/sessions/{self.session_id}/actions/unresolved")
        self.assertIsNone(unresolved.json()["unresolved"])

    async def test_a_new_move_after_any_failure_works_and_nothing_was_half_committed(self):
        for kind, text in CALLS:
            for name, fault in FAULTS:
                with self.subTest(call=kind, fault=name):
                    await self.fresh_campaign()
                    live = self.manager.get(self.session_id).game_session
                    before = (len(self.saved().history), self.saved().payload["engine_save"], live.serialize_game_state())
                    self.model.arm(kind, fault)
                    first = await self.turn(self.body(text))
                    self.assertIn(first.status_code, (200, 503), first.text)
                    if first.status_code == 503:
                        self.assert_natural(first)
                        await self.assert_untouched(*before)
                    following = await self.turn(self.body(FREE_TURN))
                    self.assertEqual(following.status_code, 200, following.text)

    async def test_retrying_the_same_action_id_applies_once(self):
        for kind, text in CALLS:
            for name, fault in FAULTS:
                with self.subTest(call=kind, fault=name):
                    await self.fresh_campaign()
                    history = len(self.saved().history)
                    self.model.arm(kind, fault)
                    body = self.body(text)
                    first = await self.turn(body)
                    calls = len(self.model.kinds)
                    retry = await self.turn(body)
                    if first.status_code == 503:
                        # D-106: the failure's not_applied answer is final for its id; the player's next try is a new id.
                        self.assertEqual(retry.status_code, 503, retry.text)
                        self.assertEqual(retry.json(), first.json(), "the refusal answers, nothing runs again")
                        self.assertEqual(len(self.model.kinds), calls, "no model call for a closed id")
                        self.assertEqual(len(self.saved().history), history)
                        body = self.body(text)
                        retry = await self.turn(body)
                    self.assertEqual(retry.status_code, 200, retry.text)
                    self.assertEqual(len(self.saved().history), history + 1, "one move, one history entry")
                    replay = await self.turn(body)
                    self.assertEqual(replay.json(), retry.json(), "the receipt answers, nothing runs again")
                    self.assertEqual(len(self.saved().history), history + 1)
                    if first.status_code == 200:
                        self.assertEqual(retry.json(), first.json())

    async def test_a_classifier_that_keeps_failing_never_stops_the_story(self):
        # This pinned a 503 on every try; the owner asked for a story reply instead of a 503.
        self.model.arm("classifier", LOOPING_CLASSIFIER_REPLY, times=3)
        for done in range(1, 4):
            response = await self.turn(self.body(CLASSIFIER_TURN))
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(len(self.saved().history), done)

    async def test_a_provider_that_keeps_failing_never_locks_and_play_resumes(self):
        self.model.arm("classifier", ConnectionError("gone"), times=3)
        for _ in range(3):
            response = await self.turn(self.body(CLASSIFIER_TURN))
            self.assertEqual(response.status_code, 503, response.text)
            self.assert_natural(response)
        self.assertEqual(len(self.saved().history), 0)
        self.assertEqual((await self.turn(self.body(CLASSIFIER_TURN))).status_code, 200)

    async def test_an_ollama_outage_found_before_the_turn_does_not_lock_either(self):
        healthy = self.model.list

        def down():
            raise ConnectionError("down")

        self.model.list = down
        failed = await self.turn(self.body(CLASSIFIER_TURN))
        self.assertEqual(failed.status_code, 503, failed.text)
        self.assertEqual(failed.json()["detail"]["code"], "ollama_unavailable")
        self.assert_natural(failed)
        self.model.list = healthy
        following = await self.turn(self.body(FREE_TURN))
        self.assertEqual(following.status_code, 200, following.text)

    async def test_a_saved_receipt_is_never_closed_as_refused(self):
        body = self.body(FREE_TURN)
        applied = await self.turn(body)
        self.assertEqual(applied.status_code, 200, applied.text)
        record = self.manager.get(self.session_id)
        refusal = {"code": "ollama_unavailable", "message": "x", "not_applied": True}
        self.assertFalse(self.manager.record_refused_action(record, body["action_id"], "0" * 64, 503, refusal))
        self.assertEqual((await self.turn(body)).json(), applied.json())


class ClassifierSchemaHasNoRoomToLoop(unittest.TestCase):
    """The loop in the real run was one id growing inside a string: the list already had maxItems, the string had nothing."""

    def unbounded(self, node, path="$"):
        found = []
        if isinstance(node, dict):
            kinds = node.get("type")
            if kinds == "string" and "maxLength" not in node and "enum" not in node and "const" not in node:
                found.append(path)
            if kinds == "array" and "maxItems" not in node:
                found.append(path)
            for key, value in node.items():
                found += self.unbounded(value, f"{path}.{key}")
        elif isinstance(node, list):
            for index, value in enumerate(node):
                found += self.unbounded(value, f"{path}[{index}]")
        return found

    def test_every_free_string_and_list_the_classifier_can_fill_has_a_limit(self):
        for require_conversation in (False, True):
            schema = interaction_adventure.intent_schema(game.INTENT_SCHEMA, require_conversation=require_conversation)
            self.assertEqual(self.unbounded(schema), [])

    def closed(self, candidates, addressee=None):
        schema = interaction_adventure.intent_schema(game.INTENT_SCHEMA, require_conversation=True)
        context = {"conversation_candidates": [{"evidence_id": key} for key in candidates], "addressee": addressee}
        return interaction_adventure.close_proposal_schema(schema, context)["$defs"]["ConversationProposal"]["properties"]

    def test_with_nothing_to_cite_the_model_can_only_write_an_empty_list(self):
        # Replayed live: 3 of 10 runaways with free strings, 0 of 16 with this list. maxLength worked; 8 x 160 was the loop.
        field = self.closed([])["candidate_evidence_ids"]
        self.assertEqual(field["maxItems"], 0)
        self.assertEqual(field["items"]["enum"], [""])

    def test_the_list_holds_only_the_ids_the_turn_offered(self):
        keys = ["npc-profile:npc_001:v1:occupation", "npc-profile:npc_001:v1:origin"]
        field = self.closed(keys)["candidate_evidence_ids"]
        self.assertEqual(field["maxItems"], 2)
        self.assertEqual(field["items"]["enum"], keys)

    def test_the_addressee_is_the_one_person_or_null(self):
        options = self.closed([], {"npc_id": "npc_004"})["addressee_id"]["anyOf"]
        self.assertIn({"type": "string", "enum": ["npc_004"]}, options)
        self.assertIn({"type": "null"}, options)
        self.assertEqual(self.closed([])["addressee_id"], {"type": "null"})

    def test_a_real_evidence_id_still_fits(self):
        proposal = interaction_adventure.ConversationProposal.model_validate({
            "candidate_evidence_ids": ["npc-profile:npc_procedural_0123456789:v1:reason_for_being_here"],
        })
        self.assertEqual(len(proposal.candidate_evidence_ids), 1)


class ReadingClient(front_tests.FrontClient):
    """The front client, keeping every call's kind; `reply` (text, done_reason) is the reading's raw answer."""

    def __init__(self):
        super().__init__()
        self.kinds = []
        self.reply = None

    def chat(self, *args, **kwargs):
        kind = call_kind(kwargs.get("format")) or "other"
        self.kinds.append(kind)
        if kind == "front" and self.reply is not None and self.fails is None:
            self.chat_calls += 1
            return {"message": {"content": self.reply[0]}, "done_reason": self.reply[1]}
        return super().chat(*args, **kwargs)


class TheReadingsOutageRule(unittest.IsolatedAsyncioTestCase):
    """Owner rule G6 ("Tekrar dene", 2026-11-19), flag on: a provider outage during the front reading answers 503,
    rolls back and spends no line; a reading that comes back but is unusable still goes on through the old chain."""

    asyncSetUp = front_tests.FrontTable.asyncSetUp
    asyncTearDown = front_tests.FrontTable.asyncTearDown
    campaign_with_npc = front_tests.FrontTable.campaign_with_npc
    open_job = front_tests.FrontTable.open_job
    routes = front_tests.FrontTable.routes
    line = front_tests.FrontTable.line
    purse = carius.OneCoinOneTruth.purse
    coin_card = carius.OneCoinOneTruth.coin_card
    coin_operations = carius.OneCoinOneTruth.coin_operations
    confirm = carius.OneCoinOneTruth.confirm
    LABELS = carius.OneCoinOneTruth.LABELS
    LINE = "etrafa şöyle bir göz atayım"
    OUTAGES = (
        ("timeout", TimeoutError("slow")),
        ("read_timeout", httpx.ReadTimeout("timed out mid-reading")),
        ("dropped", httpx.RemoteProtocolError("peer closed connection without sending complete message body")),
        ("connection", ConnectionError("gone")),
        ("server_error", ollama.ResponseError("model runner has unexpectedly stopped", 500)),
    )

    async def begin(self):
        await front_tests.FrontTable.begin(self)
        self.client = ReadingClient()
        self.enterContext(patch.object(self.app.state.ollama_adapter, "_client", self.client))

    def saved(self):
        stored = self.store.get_campaign(self.manager.get(self.session_id).campaign_id)
        return len(stored.history), stored.payload["engine_save"]

    def everything(self):
        return self.saved(), self.session.serialize_game_state(), self.session.rng.getstate()

    async def post(self, body):
        return await self.http.post(self.turn_url, json=body)

    async def test_an_outage_in_the_reading_refuses_the_line_and_saves_nothing(self):
        for name, outage in self.OUTAGES:
            with self.subTest(outage=name):
                await self.begin()
                before = self.everything()
                self.client.fails = outage
                body = {"message": self.LINE, "action_id": str(uuid.uuid4())}
                failed = await self.post(body)
                self.assertEqual(failed.status_code, 503, failed.text)
                self.assertEqual(failed.json()["detail"]["code"], "ollama_unavailable")
                self.assertIs(failed.json()["detail"]["not_applied"], True)
                self.assertEqual(self.client.kinds, ["front"], "the reading only: nothing ran after it")
                self.assertEqual(self.everything(), before)
                again = await self.post(body)
                self.assertEqual((again.status_code, again.json()), (503, failed.json()), "the closed id runs nothing")
                self.assertEqual(self.client.kinds, ["front"])
                self.assertEqual(self.everything(), before)
                # Tekrar dene: the provider is back and the same line, on a new id, plays once.
                self.client.fails = None
                self.client.kinds.clear()
                await self.line(self.LINE)
                self.assertEqual(self.client.kinds.count("front"), 1)
                self.assertEqual(self.saved()[0], before[0][0] + 1)

    async def test_a_partial_or_bad_reading_goes_on_through_the_old_chain(self):
        for name, reply in (("cut", ('{"intent": "narrative", "front": {"kind": "spe', "length")),
                            ("not_json", ("tamam, anladım", "stop")),
                            ("empty", ("", "stop"))):
            with self.subTest(reply=name):
                await self.begin()
                history = self.saved()[0]
                self.client.reply = reply
                out = await self.line(self.LINE)
                self.assertTrue(out["narration"].strip())
                self.assertEqual(self.routes()[-1]["route"], "fallback:unusable")
                # the old chain uses the held reading: no second classifier call
                self.assertEqual(self.client.kinds, ["front", "narration"])
                self.assertEqual(self.saved()[0], history + 1)

    async def test_a_reading_that_raised_without_losing_the_provider_is_no_outage(self):
        # Ruling (FA1): only a reply that never came back (no connection, a timeout, a connection dropped mid-reply)
        # is an outage, and so is a provider 5xx (fix round 1); any other error out of the call, a 4xx included,
        # stays a failed reading and the old chain answers.
        for name, error in (("runtime", RuntimeError("not a lost provider")),
                            ("client_error", ollama.ResponseError("bad request", 400))):
            with self.subTest(error=name):
                await self.begin()
                history = self.saved()[0]
                self.client.fails = error
                out = await self.line(self.LINE)
                self.assertTrue(out["narration"].strip())
                self.assertEqual(self.routes()[-1]["route"], "fallback:failed")
                self.assertEqual(self.client.kinds, ["front", "narration"])
                self.assertEqual(self.saved()[0], history + 1)

    async def test_retrying_a_coin_line_after_an_outage_reads_once_and_pays_once(self):
        await self.begin()
        self.npc["role"] = "Barmen"
        self.world.setdefault("currency", {})["player"] = 2435
        line = "al şu gümüşü, üstü kalsın"
        self.client.front = {"kind": "speak_to", "person_id": self.npc["id"], "coin_cp": 10, "deal": "tip"}
        self.client.fails = ConnectionError("gone")
        lost = {"message": line, "action_id": str(uuid.uuid4())}
        failed = await self.post(lost)
        self.assertEqual(failed.status_code, 503, failed.text)
        self.assertEqual(self.purse(), 2435)
        self.assertEqual(self.world["flags"].get("economic_offers", {}), {})
        self.assertEqual(self.coin_operations("tip"), [])
        self.client.fails = None
        self.client.kinds.clear()
        body = {"message": line, "action_id": str(uuid.uuid4())}
        self.client.narration = "Sağ ol."
        retried = await self.post(body)
        self.assertEqual(retried.status_code, 200, retried.text)
        self.assertEqual(self.client.kinds.count("front"), 1, self.client.kinds)
        card = self.coin_card(retried.json(), "tip", 10)
        paid = await self.confirm(card)
        self.assertEqual((paid["economic_resolution"]["status"], paid["economic_resolution"]["net_debit_cp"]),
                         ("applied", 10))
        self.assertEqual(self.purse(), 2425)
        self.assertEqual(len(self.coin_operations("tip")), 1)
        calls = list(self.client.kinds)
        replay = await self.post(body)
        self.assertEqual(replay.json(), retried.json(), "the receipt answers, nothing runs again")
        closed = await self.post(lost)
        self.assertEqual((closed.status_code, closed.json()), (503, failed.json()))
        self.assertEqual(self.client.kinds, calls, "a replayed id spends no reading")
        self.assertEqual(self.purse(), 2425)
        self.assertEqual(len(self.coin_operations("tip")), 1)


class IdentitySuggestionFailure(unittest.IsolatedAsyncioTestCase):
    async def test_a_failing_identity_model_touches_no_turn(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        store = CampaignStore(Path(directory.name) / "campaigns.sqlite3", bound_principal=TEST_PLAYER)
        model = ScriptedModel()
        adapter = AuthenticatedOllamaAdapter(model)
        self.enterContext(adapter.engine_binding())

        def provider(_prompt):
            raise TimeoutError("slow")

        http = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=create_app(
                session_manager=seeded_manager(campaign_store=store), ollama_adapter=adapter,
                authenticator=FixedAuthenticator(TEST_PLAYER),
                identity_suggestions=IdentitySuggestionService(provider, timeout_seconds=2),
            )),
            base_url="http://testserver",
        )
        self.addAsyncCleanup(http.aclose)
        with default_town(self, TOWN_SEED):
            created = await http.post("/api/game/campaigns", json=START)
        session_id = created.json()["session_id"]
        job = await http.post("/api/game/character-identity-suggestions", json={
            "draft_id": "draft-1", "field": "personality", "request_id": "request-1",
            "input_revision": 1, "current_text": "Sakin.", "locked": False,
        })
        self.assertEqual(job.status_code, 200, job.text)
        for _ in range(200):
            state = (await http.get("/api/game/character-identity-suggestions/request-1")).json()
            if state["status"] not in ("queued", "running"):
                break
            await asyncio.sleep(0.01)
        self.assertNotIn(state["status"], ("queued", "running", "ready"), state)
        turn = await http.post(f"/api/game/sessions/{session_id}/turn", json={
            "message": FREE_TURN, "action_id": str(uuid.uuid4()),
        })
        self.assertEqual(turn.status_code, 200, turn.text)


if __name__ == "__main__":
    unittest.main()
