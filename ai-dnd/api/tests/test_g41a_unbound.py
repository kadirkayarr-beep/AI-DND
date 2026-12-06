"""G4.1a (D-588, D-591): names pyright read as possibly unbound, loop closures, and money places held in place.

Only the annotation test was red before the change. The other tests pin the behaviour of places that were
restructured (no real UnboundLocalError path was found), so a later edit cannot make them real.
"""

from __future__ import annotations

import copy
import typing
import unittest
from unittest.mock import patch

import economic_actions as ea
import equipment_economy
import game
import bound_text
import npc_speech_boundary


class TestResolvedNarrationAnnotation(unittest.TestCase):
    def test_turn_annotation_resolves(self):
        hints = typing.get_type_hints(game._narrate_resolved_turn)
        self.assertIs(hints["resolved_turn"], game.ResolvedTurn)


class TestItemCommandRefusals(unittest.TestCase):
    def test_unbalanced_quote_is_refused_without_a_crash(self):
        session = game.create_session(seed=1)
        before = copy.deepcopy(session.world_state)
        result = equipment_economy.execute(session, '/item give "unterminated')
        action = result["action_result"]
        self.assertFalse(action["success"])
        self.assertEqual(action["status"], "rejected")
        self.assertEqual(action["action"], "equipment_transaction")
        self.assertIn("Dünya durumu değişmedi", result["narration"])
        self.assertEqual(session.world_state, before)


class TestReceiptDeltaKind(unittest.TestCase):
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


class TestLoopClosures(unittest.TestCase):
    def test_bound_row_takes_the_slots_of_its_own_link(self):
        links = [{"thread_id": "t1", "yer": "Han"}, {"thread_id": "t2", "yer": "Kule", "kisi": "Ayla"},
                 {"thread_id": "t3", "yer": "Liman", "kisi": "Bora"}]
        row = {"id": "r1", "text": "Git {yer}, {kisi} bekler.", "slots": ["yer", "kisi"]}
        self.assertEqual(bound_text._bound(row, links, 80),
                         {"id": "r1", "text": "Git Kule, Ayla bekler.", "thread_id": "t2"})

    def test_labels_are_masked_one_after_the_other_each_on_the_text_it_found(self):
        world = {"locations": {}, "npcs": []}
        with patch("living_world.visible_features", return_value=[{"name": "Kule"}, {"name": "Han"}]), \
                patch("exploration.known_locations", return_value=set()):
            masked = npc_speech_boundary.mask_visible_entity_labels("Bay Kule ve Han geldi", world)
        # "Kule" follows a capitalised word (a possible person name): kept. "Han" follows a lower-case word: masked.
        self.assertEqual(masked, "Bay Kule ve     geldi")


if __name__ == "__main__":
    unittest.main()
