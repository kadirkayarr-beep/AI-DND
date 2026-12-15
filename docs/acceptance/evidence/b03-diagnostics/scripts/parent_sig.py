import glob, json, sys


def load(root):
    run = json.load(open(sorted(glob.glob(root + r"\*\run.json"))[-1], encoding="utf-8"))
    return {r["id"].replace("api.tests.", ""): r for r in run["per_test"]}


def signature(row):
    sig = []
    for event in row["events"]:
        if event["outcome"] in ("failure", "error"):
            detail = event["detail"]
            text = detail["traceback"] if isinstance(detail, dict) else detail
            lines = [l.strip() for l in text.splitlines() if l.strip()]
            sig.append(lines[-1][:120])
    return sig


head, parent = load(sys.argv[1]), load(sys.argv[2])
for key in sorted(k for k, r in head.items() if r["outcome"] in ("failure", "error")):
    p = parent[key]
    if p["outcome"] not in ("failure", "error"):
        verdict = "pass"
    else:
        verdict = "same_signature_fail" if signature(p) == signature(head[key]) else "different_signature_fail"
    print(f"{verdict:26} {key.split('.')[-1]}")
