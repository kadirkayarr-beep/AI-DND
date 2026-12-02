"""G4.1a (D-588): names pyright read as possibly unbound and the money places held in place.

Only the annotation test was red before the change. The other tests pin the behaviour of places that were
restructured (no real UnboundLocalError path was found), so a later edit cannot make them real.
"""

from __future__ import annotations

import typing
import unittest

import economic_actions as ea
import equipment_economy
import game


class ResolvedNarrationAnnotation(unittest.TestCase):
    def test_turn_annotation_resolves(self):
        hints = typing.get_type_hints(game._narrate_resolved_turn)
        self.assertIs(hints["resolved_turn"], game.ResolvedTurn)


class ItemCommandRefusals(unittest.TestCase):
    def test_unbalanced_quote_is_refused_without_a_crash(self):
        session = game.create_session(seed=1)
        before = dict(session.world_state)
        result = equipment_economy.execute(session, '/item give "unterminated')
        action = result["action_result"]
        self.assertFalse(action["success"])
        self.assertEqual(action["status"], "rejected")
        self.assertEqual(action["action"], "equipment_transaction")
        self.assertIn("Dünya durumu değişmedi", result["narration"])
        self.assertEqual(session.world_state, before)


class ReceiptDeltaKind(unittest.TestCase):
    def test_unknown_delta_kind_is_refused(self):
        empty = ea.EconomicFacts(balances={}, stock={}, items={}, services=[], sink_totals={})
        bogus = ea.AssetDelta(owner_id="player", asset_kind=typing.cast(typing.Any, "bogus"), asset_id="cp", before=0, after=0)
        resolution = ea.EconomicResolution(
            operation_id="op", offer_id=None, purpose="entitlement", base_fingerprint="f", status="refused",
            reason_code="x", lines=[], asset_deltas=[bogus], service_rights=[], world_effects=[], refusals=[],
            public_summary="", tender_cp=None, change_cp=0, net_debit_cp=0)
        with self.assertRaises(ea.EconomicReceiptError) as caught:
            ea.validate_economic_resolution(empty, empty, resolution, confirmed_offer=None)
        self.assertEqual(caught.exception.reason, "delta_kind")


if __name__ == "__main__":
    unittest.main()
