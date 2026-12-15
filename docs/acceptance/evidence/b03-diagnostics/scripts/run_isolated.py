"""Run a command inside a fresh isolated test directory with a scrubbed environment (B03).

usage: python run_isolated.py <label> <cwd> -- <command...>
Creates runs/<stamp>-<label>/{home,tmp,db,archive}, builds the environment from an
allowlist (no tokens, no AI_DND_* from the user shell), loads the guard, runs the
command, and writes proof.json with the env, paths, guard log and worktree diff.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
WORKTREE = Path(os.environ.get("B03_TARGET", r"C:\Users\Kadir\Desktop\AI-DND-b01-isolated"))
FORBIDDEN = [
    r"C:\Users\Kadir\Desktop\AI - DND",
    r"C:\Users\Kadir\Desktop\AI-DND-v01-scene-truth",
    r"C:\Users\Kadir\Desktop\AI-DND-character-identity-persistence-proof",
    r"C:\Users\Kadir\Desktop\AI-DND-local-person-replay-review",
    r"C:\Users\Kadir\Desktop\AI-DND-lr00-fix",
    r"C:\Users\Kadir\Desktop\AI-DND-lr00-regression-map",
    r"C:\Users\Kadir\Desktop\AI-DND-npc-dialogue-stage-a",
    r"C:\Users\Kadir\Desktop\AI-DND-p2-live",
    r"C:\Users\Kadir\Documents",
    r"C:\Users\Kadir\.claude",
    r"C:\Users\Kadir\.ssh",
    r"C:\Users\Kadir\.config",
]
ALLOWLIST = ("PATH", "SystemRoot", "SYSTEMROOT", "windir", "COMSPEC", "PATHEXT",
             "PROCESSOR_ARCHITECTURE", "NUMBER_OF_PROCESSORS", "OS")


def git(*args):
    return subprocess.run(["git", "-C", str(WORKTREE), "-c", "core.fsmonitor=false", *args],
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"}).stdout.decode()


def main():
    label, cwd, command = sys.argv[1], sys.argv[2], sys.argv[sys.argv.index("--") + 1:]
    run = HERE / "runs" / f"{time.strftime('%Y%m%dT%H%M%S')}-{label}"
    for name in ("home", "tmp", "db", "archive"):
        (run / name).mkdir(parents=True, exist_ok=False)
    env = {key: os.environ[key] for key in ALLOWLIST if key in os.environ}
    env.update({
        "TEMP": str(run / "tmp"), "TMP": str(run / "tmp"), "TMPDIR": str(run / "tmp"),
        "USERPROFILE": str(run / "home"), "HOME": str(run / "home"),
        "APPDATA": str(run / "home"), "LOCALAPPDATA": str(run / "home"),
        "AI_DND_CAMPAIGN_DB": str(run / "db" / "campaigns.sqlite3"),
        "AI_DND_DISABLE_DEFAULT_APP": "1",
        "PYTHONPATH": str(HERE / os.environ.get("B03_GUARD", "guard")),
        "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1",
        "PYTHONIOENCODING": "utf-8", "GIT_OPTIONAL_LOCKS": "0",
        "B03_GUARD_LOG": str(run / "guard.log"), "B03_WORKTREE": str(WORKTREE),
        "B03_FORBIDDEN": "|".join(FORBIDDEN),
    })
    before = git("status", "--short", "--ignored", "--untracked-files=all")
    started = time.time()
    with (run / "output.log").open("wb") as log:
        completed = subprocess.run(command, cwd=cwd, env=env, stdout=log, stderr=subprocess.STDOUT)
    after = git("status", "--short", "--ignored", "--untracked-files=all")
    guard = (run / "guard.log").read_text(encoding="utf-8").splitlines() if (run / "guard.log").exists() else []
    proof = {
        "label": label, "cwd": cwd, "command": command, "exit_code": completed.returncode,
        "seconds": round(time.time() - started, 1), "run_dir": str(run),
        "env_names": sorted(env), "token_like_names": sorted(
            name for name in env if any(w in name.upper() for w in ("TOKEN", "KEY", "SECRET"))),
        "campaign_db": env["AI_DND_CAMPAIGN_DB"],
        "campaign_db_created": (run / "db" / "campaigns.sqlite3").exists(),
        "guard_name": os.environ.get("B03_GUARD", "guard"),
        "guard_blocked_events": [e for e in map(json.loads, guard) if e.get("blocked")],
        "guard_recorded_only_events": len([e for e in map(json.loads, guard) if not e.get("blocked")]),
        "worktree_status_changed": before != after,
        "worktree_status_new_lines": sorted(set(after.splitlines()) - set(before.splitlines())),
        "tracked_diff_empty": git("diff", "--stat", "HEAD") == "",
        "worktree_head": git("rev-parse", "HEAD").strip(),
    }
    (run / "proof.json").write_text(json.dumps(proof, indent=2), encoding="utf-8")
    print(json.dumps({k: proof[k] for k in ("label", "exit_code", "seconds", "run_dir",
          "token_like_names", "campaign_db_created", "guard_blocked_events",
          "worktree_status_new_lines", "tracked_diff_empty", "worktree_head")}, indent=2))
    return completed.returncode


if __name__ == "__main__":
    sys.exit(main())
