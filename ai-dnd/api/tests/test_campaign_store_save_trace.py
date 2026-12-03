"""Characterization of CampaignStore.save_campaign: the exact SQL statements, in order, and the errors it raises.

Golden file: campaign_store_save_trace.golden.json (written from the code before the function was split).
Without the file the test fails and prints what it would hold; never regenerate it to make a failing run pass.
"""
from __future__ import annotations

import hashlib
import json
import re
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

from api.auth import Principal
from api.persistence import campaign_store
from api.persistence.campaign_models import CampaignError
from api.persistence.campaign_store import CampaignStore
from api.tests.town_seed import default_town, seeded_manager

GOLDEN = Path(__file__).with_name("campaign_store_save_trace.golden.json")
PRINCIPAL = Principal(issuer="https://tests.invalid/ai-dnd", subject="save-trace-tests")
OTHER = Principal(issuer="https://tests.invalid/ai-dnd", subject="somebody-else")
TOWN_SEED = 9120
ACTION_ID = "11111111-1111-4111-8111-111111111111"
ACTION_ID_2 = "22222222-2222-4222-8222-222222222222"
HASH = "a" * 64


def _short(match: re.Match) -> str:
    text = match.group(0)
    return text if len(text) < 120 else "'<%d:%s>'" % (len(text), hashlib.sha256(text.encode()).hexdigest()[:12])


def _layout(sql: str) -> str:
    """Whitespace runs are layout (the golden keeps the old source's indentation). The UPDATE also carries the engine
    hash, a digest of the engine sources that moves with any engine edit, so only that 64-hex value is masked."""
    sql = re.sub(r"\s+", " ", sql)
    if sql.lstrip().startswith("UPDATE campaigns SET"):
        sql = re.sub(r"'[0-9a-f]{64}'", "'<engine_hash>'", sql)
    return sql


def _squeeze(result: dict) -> dict:
    return {name: {key: [_layout(sql) for sql in value] if key == "sql" else value
                   for key, value in entry.items()} for name, entry in result.items()}


class SaveTraceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = CampaignStore(Path(self.tmp.name) / "c.sqlite3", bound_principal=PRINCIPAL, allow_schema_migration=True)
        self.manager = seeded_manager(campaign_store=self.store)
        with default_town(self, TOWN_SEED):
            self.campaign_id, _, self.record, _ = self.manager.create_campaign("Trace")
        self.session = self.record.game_session
        self.trace: list[str] = []
        real_connect = self.store._connect

        def traced():
            connection = real_connect()
            connection.set_trace_callback(lambda sql: self.trace.append(re.sub(r"'(?:[^']|'')*'", _short, sql)))
            return connection

        patcher = patch.object(self.store, "_connect", traced)
        patcher.start()
        self.addCleanup(patcher.stop)
        now = patch.object(campaign_store, "_now", lambda: "2026-01-01T00:00:00+00:00")
        now.start()
        self.addCleanup(now.stop)

    def _run(self, **kwargs):
        self.trace.clear()
        kwargs.setdefault("principal", PRINCIPAL)
        try:
            metadata = self.store.save_campaign(self.campaign_id, self.session, **kwargs)
            outcome = {"ok": {k: metadata[k] for k in ("revision",) if k in metadata}}
        except CampaignError as error:
            outcome = {"error": [type(error).__name__, str(error)]}
        return {"outcome": outcome, "sql": list(self.trace)}

    def _receipt(self, action_id=ACTION_ID, **over):
        receipt = {"action_id": action_id, "request_hash": HASH,
                   "response": {"action_id": action_id, "status": "ok"}}
        receipt.update(over)
        return receipt

    def test_scenarios_match_golden(self):
        result = {}
        result["plain"] = self._run()
        result["defaults_from_store"] = self._run(journal=None, narrative_memory=None, lore_authority=None)
        result["turn_entry_listed_source"] = self._run(turn_entry={
            "player_message": "hello", "narration": "the room is quiet", "narration_source": "model"})
        result["turn_entry_unlisted_source"] = self._run(turn_entry={
            "player_message": "again", "narration": "still quiet", "narration_source": "bogus"})
        result["turn_entry_no_source"] = self._run(turn_entry={"player_message": "x", "narration": "y"})
        result["combat_entry"] = self._run(combat_history_entry={
            "event_id": str(uuid.UUID("33333333-3333-4333-8333-333333333333")), "turn_index": 1,
            "result": {"action": "attack", "status": "resolved", "success": True}})
        result["receipt_ok"] = self._run(turn_action_receipt=self._receipt())
        result["receipt_with_turn_and_combat"] = self._run(
            turn_entry={"player_message": "m", "narration": "n", "narration_source": "model"},
            combat_history_entry={"event_id": str(uuid.UUID("44444444-4444-4444-8444-444444444444")),
                                  "turn_index": 2, "result": {"action": "attack", "status": "resolved"}},
            turn_action_receipt=self._receipt(ACTION_ID_2, elapsed_s=1.5))
        result["receipt_duplicate"] = self._run(turn_action_receipt=self._receipt())
        for name, bad in {
            "receipt_bad_action_id": self._receipt("not-a-uuid"),
            "receipt_hash_short": self._receipt(request_hash="abc"),
            "receipt_hash_nonhex": self._receipt(request_hash="Z" * 64),
            "receipt_response_not_dict": self._receipt(response="x"),
            "receipt_response_mismatch": self._receipt(response={"action_id": ACTION_ID_2}),
            "receipt_response_nan": self._receipt(response={"action_id": ACTION_ID, "v": float("nan")}),
            "receipt_response_unserializable": self._receipt(response={"action_id": ACTION_ID, "v": object()}),
        }.items():
            result[name] = self._run(turn_action_receipt=bad)
        result["wrong_principal"] = self._run(principal=OTHER)
        result["bad_campaign_id_is_not_found"] = None
        self.trace.clear()
        try:
            self.store.save_campaign("not-a-campaign", self.session, principal=PRINCIPAL)
            result["bad_campaign_id_is_not_found"] = "no error"
        except CampaignError as error:
            result["bad_campaign_id_is_not_found"] = [type(error).__name__, str(error)]
        result["bad_campaign_id_is_not_found"] = {"error": result["bad_campaign_id_is_not_found"], "sql": list(self.trace)}
        text = json.dumps(result, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
        if not GOLDEN.exists():
            self.fail("NO GOLDEN FILE; its content would be: " + text)
        self.assertEqual(_squeeze(json.loads(text)), _squeeze(json.loads(GOLDEN.read_text(encoding="utf-8"))))


if __name__ == "__main__":
    unittest.main()
