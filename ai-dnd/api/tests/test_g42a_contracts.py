"""G4.2 batch A: principal and error contracts of the session manager and the campaign store."""
from __future__ import annotations

import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

import game
from api.auth import AuthenticationError
from api.persistence.campaign_models import CampaignNotFoundError, CampaignStorageError
from api.persistence.campaign_store import CampaignStore
from api.tests.auth_fixture import PLAYER_A, PLAYER_B
from api.tests.town_seed import seeded_manager


_CLAIM_OWNER = "token-1"


def _attempt_row(campaign_id: str) -> dict:
    return {
        "campaign_id": campaign_id, "trigger_id": "trigger-1", "attempt_id": "attempt-1", "owner_token": _CLAIM_OWNER,
        "canon_stamp": "stamp", "model_id": "model", "prompt_contract_version": "1", "envelope_version": "1",
        "envelope_hash": "h" * 64, "proposal_schema_version": "1", "gate_policy_version": "1",
        "incident_schema_version": "1",
    }


class _Base(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.store = CampaignStore((Path(directory.name) / "campaigns.sqlite3").resolve())
        self.campaign_id = str(uuid.uuid4())
        self.store.create_campaign(self.campaign_id, "A", game.create_session(seed=1), principal=PLAYER_A)


class TestManagerListCampaigns(_Base):
    def test_list_campaigns_takes_the_principal(self) -> None:
        other = str(uuid.uuid4())
        self.store.create_campaign(other, "B", game.create_session(seed=2), principal=PLAYER_B)
        manager = seeded_manager(campaign_store=self.store)
        self.assertEqual([row["campaign_id"] for row in manager.list_campaigns(principal=PLAYER_A)], [self.campaign_id])
        self.assertEqual([row["campaign_id"] for row in manager.list_campaigns(principal=PLAYER_B)], [other])

    def test_list_campaigns_without_any_principal_fails_closed(self) -> None:
        with self.assertRaises(AuthenticationError):
            seeded_manager(campaign_store=self.store).list_campaigns()


class TestEmergenceStorePrincipal(_Base):
    def test_get_and_compact_take_the_principal(self) -> None:
        self.assertIsNone(self.store.get_emergence_attempt(self.campaign_id, "trigger-1", principal=PLAYER_A))
        self.assertEqual(self.store.compact_emergence_attempts(self.campaign_id, principal=PLAYER_A), 0)

    def test_other_player_cannot_touch_the_attempt(self) -> None:
        won, _ = self.store.claim_emergence_attempt(_attempt_row(self.campaign_id), principal=PLAYER_A)
        self.assertTrue(won)
        self.assertIsNone(self.store.get_emergence_attempt(self.campaign_id, "trigger-1", principal=PLAYER_B))
        with self.assertRaises(CampaignNotFoundError):
            self.store.compact_emergence_attempts(self.campaign_id, principal=PLAYER_B)
        with self.assertRaises(CampaignNotFoundError):
            self.store.claim_emergence_attempt(_attempt_row(self.campaign_id), principal=PLAYER_B)
        with self.assertRaises(CampaignNotFoundError):
            self.store.update_emergence_attempt(
                self.campaign_id, "trigger-1", _CLAIM_OWNER, ("claiming",), {"status": "failed"}, principal=PLAYER_B,
            )
        row = self.store.get_emergence_attempt(self.campaign_id, "trigger-1", principal=PLAYER_A)
        if row is None:
            self.fail("The owner's attempt row must still be readable")
        self.assertEqual(row["status"], "claiming")


class TestAbandonActionContract(_Base):
    def test_a_vanished_refusal_row_is_a_storage_error_not_a_type_error(self) -> None:
        with (
            patch.object(CampaignStore, "get_refused_action", return_value=None),
            self.assertRaises(CampaignStorageError),
        ):
            self.store.abandon_action(self.campaign_id, str(uuid.uuid4()), principal=PLAYER_A)


if __name__ == "__main__":
    unittest.main()
