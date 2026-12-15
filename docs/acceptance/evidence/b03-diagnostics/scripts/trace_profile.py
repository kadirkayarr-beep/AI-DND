"""Trace the shared conversation-context test double during the 7 failing profile tests.

Wraps CapturingConversationContextClient.chat in memory only (no repo edits, no expectation
changes) and prints, per test, the sequence of model-call kinds, last_profile_field before/after,
queued classifier replies before/after, and the spoken line returned.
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
cls = module.CapturingConversationContextClient
original = cls.chat
trace = []


def traced(self, *args, **kwargs):
    schema = kwargs.get("format", {})
    props = schema.get("properties", {}) if isinstance(schema, dict) else {}
    kind = "spoken_text" if "spoken_text" in props else "intent" if "intent" in props else "other"
    before = getattr(self, "last_profile_field", "<unset>")
    queued_before = len(self.conversation_replies)
    result = original(self, *args, **kwargs)
    row = {"kind": kind, "last_field_before": before,
           "last_field_after": getattr(self, "last_profile_field", "<unset>"),
           "queued_before": queued_before, "queued_after": len(self.conversation_replies)}
    if kind == "spoken_text":
        row["spoken"] = json.loads(result["message"]["content"]).get("spoken_text")
    trace.append(row)
    return result


cls.chat = traced
for name in NAMES:
    trace.clear()
    suite = unittest.defaultTestLoader.loadTestsFromName(f"api.tests.test_campaign_api.CampaignApiTests.{name}")
    result = unittest.TestResult()
    suite.run(result)
    summary = [f"{r['kind']}[field {r['last_field_before']}->{r['last_field_after']}, queue {r['queued_before']}->{r['queued_after']}]"
               + (f" says={r['spoken']!r}" if 'spoken' in r else "") for r in trace]
    print(f"### {name}")
    print(f"    failed_events={len(result.failures) + len(result.errors)}, calls={len(trace)}")
    for line in summary:
        print("    ", line)
