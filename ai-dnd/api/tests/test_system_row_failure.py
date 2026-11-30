"""K21 (D-245, D-667): the `skipped:system` row follows the undo point and never fails.

A row that cannot be written must not fail a request that is already saved.
Driven through the real routes.
"""

from __future__ import annotations

import uuid
from typing import Any
from unittest.mock import patch

from api.tests.test_owner_play1 import OwnerPlayBase

from api.tests import test_ambient_actions as ambient
from api.tests import test_economic_action_http as economic

BROKEN_WRITER = patch("front_proposal._write_route_rows",
                      side_effect=RuntimeError("route log"))
LOG_ON = patch("front_proposal.enabled", return_value=True)


class TestEconomicRowWriterFails(economic.EconomicHttpFixture):
    """The economic card route."""

    async def test_a_failing_row_writer_leaves_the_confirm_and_its_undo(self) -> None:
        """The confirm applies, answers and keeps its undo point."""
        card = await self.card(**economic.TIP)
        action_id = str(uuid.uuid4())
        with LOG_ON, BROKEN_WRITER:
            confirmed, _ = await self.confirm(card, action_id)
        shown = (confirmed["economic_resolution"]["status"], self.purse(),
                 self.record.undo_checkpoint["action_id"] == action_id)
        if shown != ("applied", 96, True):
            self.fail(shown)


class TestAmbientRowWriterFails(OwnerPlayBase):
    """The ambient event click route."""

    http: Any  # set by the borrowed asyncSetUp, which the checker cannot see
    session_id: str
    instance: str  # set by `stage`
    record = ambient.AmbientActionsTests.record
    stage = ambient.AmbientActionsTests.stage

    async def test_a_failing_row_writer_leaves_the_click_and_its_undo(self) -> None:
        """The click answers 200 and keeps its undo point."""
        self.stage()
        action_id = str(uuid.uuid4())
        url = (f"/api/game/sessions/{self.session_id}"
               f"/ambient-events/{self.instance}/actions")
        with LOG_ON, BROKEN_WRITER:
            response = await self.http.post(
                url, json={"action_id": action_id, "action": "interact"})
        shown = (response.status_code,
                 self.record.undo_checkpoint["action_id"] == action_id)
        if shown != (200, True):
            self.fail((shown, response.text))
