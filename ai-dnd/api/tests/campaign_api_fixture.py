"""The shared HTTP fixture of the campaign API tests, as a mixin that is not a test case (D-477).

``CampaignApiFixture`` gives a test an app over a temporary campaign store with a fake model; the tests that need the
same setup list it as a base instead of borrowing another test class's ``asyncSetUp`` with a foreign ``self``.
"""
from __future__ import annotations

import gc
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, cast

import httpx

from api.auth import FixedAuthenticator
from api.main import create_app
from api.ollama_adapter import AuthenticatedOllamaAdapter
from api.persistence.campaign_store import CampaignStore
from api.tests.auth_fixture import TEST_PLAYER
from api.tests.fixed_street import use_fixed_street
from api.tests.front_reading import UnscriptedReadingError, call_kind
from api.tests.town_seed import seeded_manager

if TYPE_CHECKING:
    from unittest import IsolatedAsyncioTestCase


class FakeOllamaClient:
    def list(self):
        return {"models": [{"model": "qwen3:8b"}]}

    def chat(self, *args, **kwargs):
        if call_kind(kwargs.get("format")) == "front":
            # D-410: the engine swallows a failed reading; this one says by name that none was scripted
            raise UnscriptedReadingError(type(self).__name__)
        raise AssertionError("Campaign API tests must not call a real model.")


class CampaignApiFixture:
    async def asyncSetUp(self):
        use_fixed_street(self)
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.store = CampaignStore(
            Path(self.temporary_directory.name) / "campaigns.sqlite3",
            bound_principal=TEST_PLAYER,
        )
        self.manager = seeded_manager(campaign_store=self.store)
        adapter = AuthenticatedOllamaAdapter(FakeOllamaClient())
        # the mixin is always used with a test case, which supplies enterContext
        case = cast("IsolatedAsyncioTestCase", self)
        case.enterContext(adapter.engine_binding())
        self.app = create_app(
            session_manager=self.manager,
            ollama_adapter=adapter,
            authenticator=FixedAuthenticator(TEST_PLAYER),
        )
        self.http = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=self.app),
            base_url="http://testserver",
        )

    async def asyncTearDown(self):
        await self.http.aclose()
        # D-191: an unclosed sqlite connection (``with sqlite3.connect`` only commits) lives in a reference cycle
        # and keeps the file open until collected; Windows cannot delete an open file (WinError 32).
        # Collected only when the cleanup met such a file: a full collection in every HTTP test costs time.
        try:
            self.temporary_directory.cleanup()
        except PermissionError:
            gc.collect()
            self.temporary_directory.cleanup()
