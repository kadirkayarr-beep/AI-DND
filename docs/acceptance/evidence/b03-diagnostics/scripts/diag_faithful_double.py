"""DIAGNOSTIC ONLY: does the stale-field defect of the shared test double fully explain the 7 profile failures?

In-memory patch (no repo edits, no changed expectations): on the spoken_text route, if a scripted
classifier proposal is queued, consume it and take last_profile_field from its chosen evidence id,
as the double's own comment says a faithful model would. Then re-run the 7 tests unmodified.
"""
import json
import sys
import unittest

sys.path.insert(0, ".")
import api.tests.test_campaign_api as module

NAMES = [
    "test_conversation_proposal_rejection_and_valid_unknown_are_distinct",
    "test_free_http_profile_purpose_is_owned_by_personal_topic",
    "test_free_npc_profile_statement_uses_shared_resolution_without_forced_target",
    "test_missing_conversation_fields_reject_without_retry_or_focus_change",
    "test_model_owned_personal_purpose_phrasings_do_not_need_lexical_gate",
    "test_npc_occupation_and_origin_share_validated_profile_resolution",
    "test_profile_why_does_not_bypass_unverified_lore_safety",
]
CLASSIFIER_KEYS = {"conversation", "interaction", "operation", "quote", "include_interaction",
                   "include_conversation", "include_narration"}
cls = module.CapturingConversationContextClient
original = cls.chat


def faithful(self, *args, **kwargs):
    schema = kwargs.get("format", {})
    props = schema.get("properties", {}) if isinstance(schema, dict) else {}
    if "spoken_text" in props and self.conversation_replies and (
            CLASSIFIER_KEYS & set(self.conversation_replies[0])):
        reply = self.conversation_replies.pop(0)
        proposal = reply.get("conversation") or (reply.get("interaction") or {}).get("conversation") or {}
        chosen = (proposal.get("candidate_evidence_ids") or [None])[0]
        self.last_profile_field = chosen.rsplit(":", 1)[-1] if chosen else None
    return original(self, *args, **kwargs)


def run(patched):
    cls.chat = faithful if patched else original
    out = {}
    for name in NAMES:
        suite = unittest.defaultTestLoader.loadTestsFromName(f"api.tests.test_campaign_api.CampaignApiTests.{name}")
        result = unittest.TestResult()
        suite.run(result)
        out[name] = len(result.failures) + len(result.errors)
    return out


baseline, patched = run(False), run(True)
print("unpatched events:", sum(baseline.values()), "| patched events:", sum(patched.values()))
for name in NAMES:
    print(f"  {name}: {baseline[name]} -> {patched[name]}")
