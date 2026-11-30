"""D-245: the endpoints that are not a turn (undo, the economic card, spell preparation, a species action) leave one
short route row each, marked `skipped:system`, so the play measurement shows them and `share` does not count them
as free lines. The row holds ids and kinds only."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
import uuid
from pathlib import Path
from typing import Any, cast
from unittest.mock import patch

import httpx

import front_proposal
from api.auth import FixedAuthenticator
from api.main import create_app
from api.ollama_adapter import AuthenticatedOllamaAdapter
from api.persistence.campaign_store import CampaignStore
from api.session_manager import SessionManager
from api.tests.auth_fixture import TEST_PLAYER
from api.tests import test_roadmap_r04_commit_boundary as r04  # module import: its tests are not re-collected here
from api.tests.test_campaign_time import scene
from api.tests.test_model_failure_never_locks import ScriptedModel
from api.tests.test_spell_preparation_4c2 import prepper
from api.tests.town_seed import fixed_town


class SystemRouteRowTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.store = CampaignStore(Path(self.temporary_directory.name) / "campaigns.sqlite3", bound_principal=TEST_PLAYER)
        self.manager = SessionManager(session_factory=scene, campaign_store=self.store)  # a registered scene starts the clock
        adapter = AuthenticatedOllamaAdapter(ScriptedModel())
        self.enterContext(adapter.engine_binding())
        self.app = create_app(session_manager=self.manager, ollama_adapter=adapter, authenticator=FixedAuthenticator(TEST_PLAYER))
        self.http = httpx.AsyncClient(transport=httpx.ASGITransport(app=self.app), base_url="http://testserver")

    async def asyncTearDown(self):
        await self.http.aclose()

    async def begin(self, flag="1"):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.route_file = Path(directory.name) / "routes.jsonl"
        self.enterContext(patch.dict(os.environ, {"AI_DND_FRONT_PROPOSAL": flag, "AI_DND_ROUTE_LOG": str(self.route_file)}))
        with fixed_town(self, 24501):
            created = await self.http.post("/api/game/campaigns", json={"death_mode": "NORMAL"})
        self.assertEqual(created.status_code, 200, created.text)
        self.sid = created.json()["session_id"]
        return self.manager.get(self.sid)

    def rows(self):
        if not self.route_file.exists():
            return []
        return [json.loads(line) for line in self.route_file.read_text(encoding="utf-8").splitlines()]

    def assert_one_system_row(self, owner, earlier=0):
        rows = self.rows()[earlier:]
        self.assertEqual(len(rows), 1, rows)
        row = rows[0]
        self.assertEqual((row["route"], row["owner"], row["status"], row["narration_source"], row["model_calls"],
                          row["reached_model"]), ("skipped:system", owner, "completed", "deterministic_system", 0, False))
        self.assertEqual(front_proposal.share(rows)["free_lines"], 0)

    async def long_rest(self):
        action_id = str(uuid.uuid4())
        response = await self.http.post(f"/api/game/sessions/{self.sid}/species-actions",
                                        json={"action": "long_rest", "action_id": action_id})
        self.assertEqual(response.status_code, 200, response.text)
        return action_id

    async def test_species_action_leaves_a_row(self):
        await self.begin()
        await self.long_rest()
        self.assert_one_system_row("species_action")

    async def test_spell_prepare_leaves_a_row(self):
        record = await self.begin()
        prepper("Wizard", record.game_session)
        response = await self.http.post(f"/api/game/sessions/{self.sid}/spellcasting/prepare",
                                        json={"action_id": str(uuid.uuid4()), "prepared": ["Magic Missile"]})
        self.assertEqual(response.status_code, 200, response.text)
        self.assert_one_system_row("spell_prepare")

    async def test_economic_card_leaves_a_row(self):
        record = await self.begin()
        world = record.game_session.world_state
        world["npcs"] = [{"id": "barman", "name": "Marek", "role": "Barmen", "location": world["location"], "current_hp": 10}]
        world["currency"] = {"player": 100, "barman": 0}
        self.manager.save_campaign(cast("str", record.campaign_id))
        with patch("api.main.ECONOMIC_ACTIONS_ENABLED", True):
            response = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json={
                "message": "Teklif hazırla", "action_id": str(uuid.uuid4()),
                "economic_action": {"kind": "prepare", "proposal": {"purpose": "tip", "recipient_id": "barman", "amount_cp": 4}}})
        self.assertEqual(response.status_code, 200, response.text)
        self.assert_one_system_row("economic")

    async def test_flag_off_writes_nothing(self):
        await self.begin(flag="0")
        await self.long_rest()
        self.assertEqual(self.rows(), [])


class UndoRowTests(unittest.IsolatedAsyncioTestCase):
    post = r04.CommitBoundaryTests.post
    http: httpx.AsyncClient  # set by the borrowed asyncSetUp
    created: dict[str, Any]

    def _borrowed(self) -> r04.CommitBoundaryTests:
        return cast("r04.CommitBoundaryTests", self)

    async def asyncSetUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.route_file = Path(directory.name) / "routes.jsonl"
        self.enterContext(patch.dict(os.environ, {"AI_DND_FRONT_PROPOSAL": "1", "AI_DND_ROUTE_LOG": str(self.route_file)}))
        with fixed_town(self, 24502):
            await r04.CommitBoundaryTests.asyncSetUp(self._borrowed())

    async def asyncTearDown(self):
        await r04.CommitBoundaryTests.asyncTearDown(self._borrowed())

    async def test_undo_leaves_a_row(self):
        turn_id = str(uuid.uuid4())
        self.assertEqual((await self.post(turn_id)).status_code, 200)
        earlier = len(self.route_file.read_text(encoding="utf-8").splitlines()) if self.route_file.exists() else 0
        response = await self.http.post(f"/api/game/sessions/{self.created['session_id']}/undo",
                                        json={"action_id": str(uuid.uuid4()), "target_action_id": turn_id})
        self.assertEqual(response.status_code, 200, response.text)
        rows = [json.loads(line) for line in self.route_file.read_text(encoding="utf-8").splitlines()][earlier:]
        self.assertEqual([(row["route"], row["owner"], row["status"], row["narration_source"], row["model_calls"])
                          for row in rows], [("skipped:system", "undo", "completed", "deterministic_system", 0)])


if __name__ == "__main__":
    unittest.main()
