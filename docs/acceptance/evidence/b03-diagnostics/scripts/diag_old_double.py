"""DIAGNOSTIC ONLY: HEAD product + HEAD tests, but the shared double taken from the parent commit (cb40a59).

Separates 'the double changed in 83c6ebd' from 'the product (ai-dnd/game.py etc.) changed in 83c6ebd'
for the 7 profile tests. In-memory swap; no repo edits, no changed expectations.
"""
import importlib.util
import sys
import unittest

sys.path.insert(0, ".")
import api.tests.test_campaign_api as head

PARENT_FILE = r"C:\Users\Kadir\Desktop\AI-DND-b03-parent\ai-dnd\api\tests\test_campaign_api.py"
spec = importlib.util.spec_from_file_location("parent_test_campaign_api", PARENT_FILE)
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)

NAMES = [
    "test_conversation_proposal_rejection_and_valid_unknown_are_distinct",
    "test_free_http_profile_purpose_is_owned_by_personal_topic",
    "test_free_npc_profile_statement_uses_shared_resolution_without_forced_target",
    "test_missing_conversation_fields_reject_without_retry_or_focus_change",
    "test_model_owned_personal_purpose_phrasings_do_not_need_lexical_gate",
    "test_npc_occupation_and_origin_share_validated_profile_resolution",
    "test_profile_why_does_not_bypass_unverified_lore_safety",
]
head_double = head.CapturingConversationContextClient
old_double = parent.CapturingConversationContextClient


def run(double):
    head.CapturingConversationContextClient = double
    out = {}
    for name in NAMES:
        suite = unittest.defaultTestLoader.loadTestsFromName(f"api.tests.test_campaign_api.CampaignApiTests.{name}")
        result = unittest.TestResult()
        suite.run(result)
        out[name] = [text.strip().splitlines()[-1][:150] for _, text in [*result.failures, *result.errors]]
    return out


with_head, with_old = run(head_double), run(old_double)
print("=== DIAG-OLD-DOUBLE")
print("HEAD double events:", sum(map(len, with_head.values())), "| parent (old) double events:", sum(map(len, with_old.values())))
for name in NAMES:
    print(f"{name}: {len(with_head[name])} -> {len(with_old[name])}")
    if with_old[name]:
        print("    old-double failures:", with_old[name])
