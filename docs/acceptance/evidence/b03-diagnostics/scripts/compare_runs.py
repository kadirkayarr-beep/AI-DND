import json, glob, sys
def load(root):
    run = json.load(open(sorted(glob.glob(root + r"\*\run.json"))[-1], encoding="utf-8"))
    return {r["id"].replace("api.tests.", ""): r for r in run["per_test"]}
head, parent = load(sys.argv[1]), load(sys.argv[2])
bad = lambda r: r["outcome"] in ("failure", "error")
fh = {k for k, r in head.items() if bad(r)}
fp = {k for k, r in parent.items() if bad(r)}
print("ids in both runs:", len(set(head) & set(parent)), "| only head:", len(set(head) - set(parent)), "| only parent:", len(set(parent) - set(head)))
print("fail at HEAD:", len(fh), "| fail at PARENT:", len(fp))
print("fail at both:", len(fh & fp))
print("fail at HEAD only (NEW at 83c6ebd):", sorted(fh - fp))
print("fail at PARENT only (repaired by 83c6ebd):", len(fp - fh))
def tail(row):
    for e in row["events"]:
        if e["outcome"] in ("failure", "error"):
            d = e["detail"]; t = d if isinstance(d, str) else json.dumps(d, ensure_ascii=False)
            ls = [l.strip() for l in t.splitlines() if l.strip()]
            return " | ".join(ls[-3:])[:330]
    return ""
print("\n--- failing at BOTH: last lines at PARENT vs HEAD")
for k in sorted(fh & fp):
    print(k.split(".")[-1]); print("   parent:", tail(parent[k])); print("   head  :", tail(head[k]))
