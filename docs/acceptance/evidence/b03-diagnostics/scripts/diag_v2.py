"""DIAGNOSTIC ONLY (variant 2): V1 plus 'a faithful model does not repeat the previous question's fact'.

On the spoken_text route: if a scripted classifier proposal is queued, consume it and take the field
from it (V1); otherwise reset last_profile_field to None. In-memory only; expectations untouched.
"""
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
KEYS = {"conversation", "interaction", "operation", "quote", "include_interaction",
        "include_conversation", "include_narration"}
cls = module.CapturingConversationContextClient
original = cls.chat


def v2(self, *args, **kwargs):
    schema = kwargs.get("format", {})
    props = schema.get("properties", {}) if isinstance(schema, dict) else {}
    if "spoken_text" in props:
        if self.conversation_replies and (KEYS & set(self.conversation_replies[0])):
            reply = self.conversation_replies.pop(0)
            proposal = reply.get("conversation") or (reply.get("interaction") or {}).get("conversation") or {}
            chosen = (proposal.get("candidate_evidence_ids") or [None])[0]
            self.last_profile_field = chosen.rsplit(":", 1)[-1] if chosen else None
        else:
            self.last_profile_field = None
    return original(self, *args, **kwargs)


def tails(patched):
    cls.chat = v2 if patched else original
    rows = {}
    for name in NAMES:
        suite = unittest.defaultTestLoader.loadTestsFromName(f"api.tests.test_campaign_api.CampaignApiTests.{name}")
        result = unittest.TestResult()
        suite.run(result)
        rows[name] = [text.strip().splitlines()[-1][:140] for _, text in [*result.failures, *result.errors]]
    return rows


plain, fixed = tails(False), tails(True)
print("=== DIAG-V2")
print("unpatched events:", sum(len(v) for v in plain.values()), "| v2 events:", sum(len(v) for v in fixed.values()))
for name in NAMES:
    print(name, len(plain[name]), "->", len(fixed[name]))
    if fixed[name]:
        print("    v2:", fixed[name])
