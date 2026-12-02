"""Registry pins of a uv.lock as `name==version` lines (the pip-audit input; the project's own virtual package is skipped).

CLI (run from ai-dnd/): python -m scripts.quality_gate.lock_pins ../uv.lock
"""
from __future__ import annotations

import sys
import tomllib
from pathlib import Path


def pins(lock_text: str) -> list[str]:
    packages = tomllib.loads(lock_text).get("package")
    if not packages:
        raise ValueError("uv.lock has no [[package]] entries")
    found = sorted(f"{p['name']}=={p['version']}" for p in packages if "registry" in p.get("source", {}))
    if not found:
        raise ValueError("uv.lock has no registry packages")
    return found


if __name__ == "__main__":
    print("\n".join(pins(Path(sys.argv[1]).read_text(encoding="utf-8"))))
