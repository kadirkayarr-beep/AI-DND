"""D-218: run every Python test module (api/tests/test_*.py and ai-dnd/test_*.py) in CI, optionally as one shard of N.

api/tests has no __init__.py, so `unittest discover` cannot start there; modules are passed by dotted name instead.
test_regression.py is a script, not a unittest module (D-342): CI runs it as `python test_regression.py` in its own step.
Usage (from ai-dnd/): python scripts/full_python_suite.py --shard 2 --of 4
"""
import argparse
from pathlib import Path
import subprocess  # nosec B404 - subprocess with fixed argv lists only, no shell
import sys


SCRIPT_MODULES = {"test_regression"}
# D-292: importing this module makes a real Ollama request fail loudly
OLLAMA_GUARD = "api.tests.test_no_real_ollama"


def modules(root: Path) -> list[str]:
    api = ["api.tests." + path.stem for path in (root / "api" / "tests").glob("test_*.py")]
    top = [path.stem for path in root.glob("test_*.py") if path.stem not in SCRIPT_MODULES]
    return sorted(api + top)


def shard(names: list[str], index: int, count: int) -> list[str]:
    if count < 1 or not 1 <= index <= count:
        raise ValueError(f"shard {index} of {count} does not exist")
    return names[index - 1::count]


def guarded(names: list[str]) -> list[str]:
    """Put the guard module first, once: it guards only the process that imports it."""
    return [OLLAMA_GUARD, *(name for name in names if name != OLLAMA_GUARD)]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--shard", type=int, default=1)
    parser.add_argument("--of", type=int, default=1)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    chosen = guarded(shard(modules(root), args.shard, args.of))
    print(f"shard {args.shard}/{args.of}: {len(chosen)} modules", flush=True)
    return subprocess.call([sys.executable, "-m", "unittest", *chosen], cwd=root)  # nosec B603 - fixed argv list, no shell, no user input


if __name__ == "__main__":
    sys.exit(main())
