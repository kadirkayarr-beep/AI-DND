"""Second-version generator for docs/acceptance/failure-contracts.json (B03, after independent review).

Adds the parent-commit comparison with failure signatures, the old-double swap result, retained
evidence copies with digests, structured Rev2 references, and an append-only history entry.
"""
import glob
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

sys.path.insert(0, r"C:\Users\Kadir\Desktop\AI-DND-b01-isolated\tools\acceptance")
import failure_contract as contract_owner  # noqa: E402

ISO = Path(__file__).resolve().parent
REPO = Path(r"C:\Users\Kadir\Desktop\AI-DND-b01-isolated")
ACC = REPO / "docs" / "acceptance"
EVID = ACC / "evidence"
SOURCE_SHA = "78b380384e70832156d2d9aa2785192bbbbdb74b"
PARENT_SHA = "cb40a59a6cbb6f331f41732dfb88c28e98a37c1c"
COMMAND = ("python ai-dnd/scripts/run_regression_evidence.py api.tests.test_campaign_api "
           "api.tests.test_default_npc_targeting api.tests.test_stability_repairs")
FRAME = re.compile(r'File "[^"]*[\\/](test_[a-z0-9_]+\.py)", line (\d+), in ')
PROFILE = "test_campaign_api.CampaignApiTests."

# (plan class, owner, evidence_status, cause_class, diagnostic, approved refs)
PROFILE_REFS = ["§16.7", "§18.6", "ANL 02", "BIL 02"]
TABLE = {
    PROFILE + "test_conversation_proposal_rejection_and_valid_unknown_are_distinct": (
        "schema_double", "W02", "CONFIRMED_BY_DIAGNOSTIC", "test_fixture_double",
        "Passes (0 events) when only the shared double is replaced by its parent-commit version.", PROFILE_REFS),
    PROFILE + "test_missing_conversation_fields_reject_without_retry_or_focus_change": (
        "schema_double", "W02", "CONFIRMED_BY_DIAGNOSTIC", "test_fixture_double",
        "Passes (0 events) when only the shared double is replaced by its parent-commit version.", PROFILE_REFS),
    PROFILE + "test_free_http_profile_purpose_is_owned_by_personal_topic": (
        "schema_double", "W02", "CONFIRMED_BY_DIAGNOSTIC", "test_fixture_double",
        "Passes (0 events) with the parent-commit double and with the in-memory variant 2 double.", PROFILE_REFS),
    PROFILE + "test_free_npc_profile_statement_uses_shared_resolution_without_forced_target": (
        "schema_double", "W02", "PREEXISTING_NOT_DOUBLE", "unresolved",
        "Still fails with the parent-commit double, with the failure signature it had at the parent commit; the cause is not the 83c6ebd double change.", PROFILE_REFS),
    PROFILE + "test_model_owned_personal_purpose_phrasings_do_not_need_lexical_gate": (
        "schema_double", "W02", "PREEXISTING_NOT_DOUBLE", "unresolved",
        "Still fails with the parent-commit double, with the failure signature it had at the parent commit; the cause is not the 83c6ebd double change.", PROFILE_REFS),
    PROFILE + "test_npc_occupation_and_origin_share_validated_profile_resolution": (
        "schema_double", "W02", "PREEXISTING_NOT_DOUBLE", "unresolved",
        "Still fails with the parent-commit double, with the failure signature it had at the parent commit; the cause is not the 83c6ebd double change.", PROFILE_REFS),
    PROFILE + "test_profile_why_does_not_bypass_unverified_lore_safety": (
        "schema_double", "W02", "PREEXISTING_NOT_DOUBLE", "unresolved",
        "Still fails with the parent-commit double, with the failure signature it had at the parent commit; relates to unverified lore safety (BIL 01, S15) rather than profile selection.",
        ["§16.7", "§18.6", "BIL 01", "S15"]),
    "test_default_npc_targeting.DefaultNpcTargetingTests.test_default_npc_place_statement_keeps_attribution_after_resume_and_respects_locked_target": (
        "attributed_speech_contract", "W03", "REPRODUCED_CAUSE_NOT_VERIFIED", "unresolved",
        "Reproduced at HEAD and at the parent commit; the plan and design section 16.7 point to the attributed-speech contract, not independently verified. The failure text contains a randomly generated inn name (nondeterministic fixture, observed in three runs).",
        ["§16.7", "S12", "A17"]),
    "test_stability_repairs.TurnIntegrityTests.test_ruler_question_answers_from_lore_without_scene_writes": (
        "fixture_city_metadata", "W04", "REPRODUCED_CAUSE_NOT_VERIFIED", "unresolved",
        "Identical failure at HEAD and at the parent commit; fixture city metadata cause comes from design section 16.7, not independently verified.",
        ["§16.7", "A17"]),
    "test_stability_repairs.CrossSessionTests.test_attack_lore_and_reload_do_not_cross_write": (
        "fixture_city_metadata", "W04", "REPRODUCED_CAUSE_NOT_VERIFIED", "unresolved",
        "Same assertion class as the other ruler method at HEAD; at the parent commit it failed earlier (CombatRequestError). Cause from design section 16.7, not independently verified.",
        ["§16.7", "A17"]),
    "test_stability_repairs.NarrationAndCoreTests.test_texture_and_feature_names_are_not_people": (
        "product_filter", "W05", "REPRODUCED_CAUSE_NOT_VERIFIED", "unresolved",
        "Identical failure at HEAD and at the parent commit; product-filter cause comes from design section 16.7, not independently verified.",
        ["§16.7", "A17"]),
}
BEHAVIOR = {
    "schema_double": "Design Rev2 {refs}: a profile question is answered from the NPC's own validated, attributed profile fact for the asked topic; a rejected or off-topic proposal must not leak another profile fact or move conversation focus; a test double must imitate the current classifier contract and not blur which layer a test exercises.",
    "attributed_speech_contract": "Design Rev2 {refs}: the original attributed NPC speech is kept; only a separate narrator note may reflect the player-known lock state.",
    "fixture_city_metadata": "Design Rev2 {refs}: with a verified city binding and the current_ruler intent, an indirect ruler question is answered from loaded lore without scene writes.",
    "product_filter": "Design Rev2 {refs}: a generic object or texture name is distinguished from an invented person without removing secret protection.",
}
D4 = "test_default_npc_targeting.DefaultNpcTargetingTests.test_default_npc_place_statement_keeps_attribution_after_resume_and_respects_locked_target"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def latest(pattern):
    return Path(sorted(glob.glob(str(pattern)))[-1])


def load(path):
    return json.loads((Path(path) / "run.json").read_text(encoding="utf-8"))


def failing(run):
    return {r["id"].replace("api.tests.", ""): r for r in run["per_test"] if r["outcome"] in ("failure", "error")}


def event_text(event):
    detail = event["detail"]
    return detail["traceback"] if isinstance(detail, dict) else detail


def last_lines(row):
    return contract_owner.failure_signature(row)


run1_dir, run2_dir = latest(ISO / "archive_b03" / "*"), latest(ISO / "archive_b03_v2" / "*")
parent_dir = latest(ISO / "archive_parent" / "*")
run1, run2, parent = load(run1_dir), load(run2_dir), load(parent_dir)
f1, f2, fp = failing(run1), failing(run2), failing(parent)
assert set(f1) == set(f2) == set(TABLE), "failing set differs between runs or from the classification table"
reproduced = all(last_lines(f1[k]) == last_lines(f2[k]) for k in f1)

# retained evidence (copies + digests)
files = {}


def keep(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    files[str(target.relative_to(ACC)).replace("\\", "/")] = sha256(target)


keep(run2_dir / "run.json", EVID / "b03-anchors-78b3803-v2" / "run.json")
keep(run2_dir / "output.log", EVID / "b03-anchors-78b3803-v2" / "output.log")
keep(parent_dir / "run.json", EVID / "b03-parent-cb40a59" / "run.json")
keep(parent_dir / "output.log", EVID / "b03-parent-cb40a59" / "output.log")
for name in ("run.json", "output.log"):
    p = EVID / "b03-anchors-78b3803" / name
    files[str(p.relative_to(ACC)).replace("\\", "/")] = sha256(p)
for label in ("b03-trace", "b03-diag-faithful", "b03-diag-v2", "b03-diag-old-double", "b03-anchors-v2",
              "b03-parent-anchors", "b03-anchors"):
    for rundir in sorted((ISO / "runs").glob(f"*-{label}")):
        proof = rundir / "proof.json"
        if proof.exists():
            keep(proof, EVID / "b03-diagnostics" / "proofs" / f"{rundir.name}.proof.json")
for label in ("b03-trace", "b03-diag-faithful", "b03-diag-v2", "b03-diag-old-double"):
    rundir = sorted((ISO / "runs").glob(f"*-{label}"))[-1]
    keep(rundir / "output.log", EVID / "b03-diagnostics" / f"{label}.output.log")
for script in ("run_isolated.py", "trace_profile.py", "diag_faithful_double.py", "diag_v2.py",
               "diag_old_double.py", "parent_sig.py", "compare_runs.py", "build_contracts_v2.py"):
    keep(ISO / script, EVID / "b03-diagnostics" / "scripts" / script)
keep(ISO / "guard" / "sitecustomize.py", EVID / "b03-diagnostics" / "scripts" / "guard-v1.sitecustomize.py")
keep(ISO / "guard2" / "sitecustomize.py", EVID / "b03-diagnostics" / "scripts" / "guard-v2.sitecustomize.py")

run_rel = "docs/acceptance/evidence/b03-anchors-78b3803-v2/run.json"
run_digest = sha256(EVID / "b03-anchors-78b3803-v2" / "run.json")
log_digest = sha256(EVID / "b03-anchors-78b3803-v2" / "output.log")
old_double = "docs/acceptance/evidence/b03-diagnostics/b03-diag-old-double.output.log"

rows = []
for method, row in f2.items():
    plan_class, owner, status, cause, diagnostic, refs = TABLE[method]
    if method not in fp:
        parent_outcome = "pass"
    else:
        parent_outcome = "same_signature_fail" if last_lines(fp[method]) == last_lines(row) else "different_signature_fail"
    events = [e for e in row["events"] if e["outcome"] in ("failure", "error")]
    for index, event in enumerate(events, 1):
        text = event_text(event)
        frames = FRAME.findall(text)
        file_name, line = frames[-1] if frames else ("", "0")
        rows.append({
            "method_id": "api.tests." + method,
            "assertion_id": f"api.tests.{method}#{index}@{file_name}:{line}",
            "plan_cause_class": plan_class,
            "cause_class": cause,
            "cause_class_basis": "measured_by_double_swap" if status == "CONFIRMED_BY_DIAGNOSTIC" else "not_established",
            "evidence_status": status,
            "diagnostic": diagnostic,
            "approved_behavior": BEHAVIOR[plan_class].format(refs=", ".join(refs)),
            "approved_behavior_refs": refs,
            "owner_task": owner,
            "parent_outcome": parent_outcome,
            "parent_signature_note": ("The failure text contains a randomly generated inn name (Nuri, Tamsin and Lidda in three runs): the fixture is nondeterministic; the name is masked when comparing signatures." if method == D4 else ""),
            "double_change_sufficient": status == "CONFIRMED_BY_DIAGNOSTIC",
            "assertion_error": [l.strip() for l in text.splitlines() if l.strip()][-1][:200],
            "assertion_trace_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "expectation_changed": False,
            "before_evidence": {
                "source_sha": SOURCE_SHA, "command": COMMAND, "run_json": run_rel,
                "run_json_sha256": run_digest, "output_log_sha256": log_digest,
                "isolated": True, "runtime_sha": "UNKNOWN",
                "diagnostic_artifacts": [old_double] if status != "REPRODUCED_CAUSE_NOT_VERIFIED" else [],
            },
        })

previous = ACC / "failure-contracts.json"
v1_copy = EVID / "b03-triage-history" / "failure-contracts.v1.json"
v1_copy.parent.mkdir(parents=True, exist_ok=True)
if not v1_copy.exists():
    shutil.copyfile(previous, v1_copy)
v1 = json.loads(v1_copy.read_text(encoding="utf-8"))
history = list(v1["history"]) + [{
    "entry": len(v1["history"]) + 1, "action": "reclassify_after_review_and_old_double_swap",
    "source_sha": SOURCE_SHA, "rows": len(rows),
    "previous_contract": "docs/acceptance/evidence/b03-triage-history/failure-contracts.v1.json",
    "previous_contract_sha256": sha256(v1_copy),
}]
status_methods = {}
for row in rows:
    status_methods.setdefault(row["method_id"], row["evidence_status"])
confirmed = sum(1 for s in status_methods.values() if s == "CONFIRMED_BY_DIAGNOSTIC")
contract = {
    "schema_version": 2,
    "triage_status": "PLAN_CLASS_PARTIALLY_CONFIRMED" if 0 < confirmed < len(status_methods) else "PLAN_CLASS_NOT_CONFIRMED",
    "measured": {
        "source_sha": SOURCE_SHA, "source_tree": "HEAD plus untracked B01-B03 files only (tracked diff empty)",
        "selected_methods": len(run2["selected_test_ids"]), "executed_methods": len(run2["executed_test_ids"]),
        "failed_methods": len(status_methods), "failed_assertions": len(rows),
        "reproduced_in_second_run": reproduced,
        "first_run": "docs/acceptance/evidence/b03-anchors-78b3803/run.json (isolation guard v1)",
        "canonical_run": run_rel + " (isolation guard v2)",
        "parent_commit": PARENT_SHA, "parent_failed_methods": len(fp),
        "parent_only_failures_repaired_by_83c6ebd": len(set(fp) - set(f2)),
        "parent_run": "docs/acceptance/evidence/b03-parent-cb40a59/run.json (isolation guard v1)",
        "audit_ledger_available": False,
        "note": "Counts are measured from retained run.json files, not copied from the earlier audit report; the audit ledger itself was not available, so ID parity is against these fresh runs.",
    },
    "evidence_files": dict(sorted(files.items())),
    "history": history,
    "rows": rows,
}
previous.write_text(json.dumps(contract, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("rows:", len(rows), "methods:", len(status_methods), "confirmed methods:", confirmed,
      "| reproduced:", reproduced, "| files retained:", len(files))
print("statuses:", {s: sum(1 for v in status_methods.values() if v == s) for s in set(status_methods.values())})
