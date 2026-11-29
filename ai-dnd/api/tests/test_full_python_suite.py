"""D-218: CI runs every Python test module, split into shards that together cover each module exactly once."""
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import full_python_suite as suite


def _ci_shards() -> list[int]:
    text = (ROOT.parent / ".github" / "workflows" / "ai-dnd-ci.yml").read_text(encoding="utf-8")
    match = re.search(r"shard: \[([0-9, ]+)\]", text)
    return [int(part) for part in match.group(1).split(",")]


class FullPythonSuite(unittest.TestCase):
    def test_every_test_module_is_listed_by_dotted_name(self):
        listed = suite.modules(ROOT)
        api = ["api.tests." + p.stem for p in (ROOT / "api" / "tests").glob("test_*.py")]
        top = [p.stem for p in ROOT.glob("test_*.py") if p.stem not in suite.SCRIPT_MODULES]
        self.assertEqual(listed, sorted(api + top))
        self.assertIn("api.tests.test_full_python_suite", listed)

    def test_the_top_level_test_modules_run_too_except_the_script(self):
        # D-218, D-329: the 33 test modules in ai-dnd/ itself ran in no CI job; test_regression is a script (D-342).
        listed = suite.modules(ROOT)
        top = sorted(p.stem for p in ROOT.glob("test_*.py"))
        self.assertGreaterEqual(len(top), 34)
        self.assertEqual(suite.SCRIPT_MODULES, {"test_regression"})
        for name in top:
            self.assertEqual(name in listed, name not in suite.SCRIPT_MODULES, name)

    def test_only_test_files_directly_in_the_two_folders_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            tests = Path(tmp) / "api" / "tests"
            (tests / "journeys").mkdir(parents=True)
            for name in ("test_b.py", "test_a.py", "helper.py", "town_seed.py", "test_c.txt"):
                (tests / name).write_text("", encoding="utf-8")
            (tests / "journeys" / "test_nested.py").write_text("", encoding="utf-8")
            for name in ("test_top.py", "test_regression.py", "game.py", "test_top.txt"):
                (Path(tmp) / name).write_text("", encoding="utf-8")
            self.assertEqual(suite.modules(Path(tmp)), ["api.tests.test_a", "api.tests.test_b", "test_top"])

    def test_shards_cover_each_module_exactly_once(self):
        names = [f"api.tests.test_{i:03d}" for i in range(23)]
        for count in (1, 2, 4, 7):
            parts = [suite.shard(names, index, count) for index in range(1, count + 1)]
            joined = [name for part in parts for name in part]
            self.assertEqual(sorted(joined), names, count)
            self.assertEqual(len(joined), len(set(joined)), count)
            self.assertTrue(all(parts), count)

    def test_a_shard_outside_the_count_is_refused(self):
        for index, count in ((0, 4), (5, 4), (1, 0)):
            with self.assertRaises(ValueError):
                suite.shard(["api.tests.test_a"], index, count)

    def test_the_real_suite_splits_into_the_ci_shard_count_without_empty_shards(self):
        listed = suite.modules(ROOT)
        count = len(_ci_shards())
        parts = [suite.shard(listed, index, count) for index in range(1, count + 1)]
        self.assertEqual(sorted(name for part in parts for name in part), listed)
        self.assertTrue(all(parts))

    def test_every_shard_loads_the_real_ollama_guard_first_and_once(self) -> None:
        """D-292: the guard works only in the process that imports it."""
        listed = suite.modules(ROOT)
        for count in (1, 2, len(_ci_shards())):
            for index in range(1, count + 1):
                part = suite.shard(listed, index, count)
                run = suite.guarded(part)
                self.assertEqual(run[0], suite.OLLAMA_GUARD, (index, count))
                self.assertEqual(run.count(suite.OLLAMA_GUARD), 1, (index, count))
                self.assertEqual(
                    {name for name in run if name != suite.OLLAMA_GUARD},
                    {name for name in part if name != suite.OLLAMA_GUARD},
                )

    def test_the_guard_module_is_a_real_test_module(self) -> None:
        """The module the shards load first is one the suite lists too."""
        self.assertIn(suite.OLLAMA_GUARD, suite.modules(ROOT))

    def test_the_run_command_hands_unittest_the_guard_first(self) -> None:
        """The command line `main` builds starts with the guard."""
        argv = ["full_python_suite.py", "--shard", "2", "--of", "6"]
        with (
            patch.object(suite.subprocess, "call", return_value=0) as call,
            patch.object(sys, "argv", argv),
        ):
            self.assertEqual(suite.main(), 0)
        self.assertEqual(
            call.call_args.args[0][1:4],
            ["-m", "unittest", suite.OLLAMA_GUARD],
        )

    def test_ci_runs_six_shards_and_tells_each_shard_the_same_count(self):
        # Kadir 2026-11-15: 6 shards instead of 4 to shorten the wait on each PR.
        text = (ROOT.parent / ".github" / "workflows" / "ai-dnd-ci.yml").read_text(encoding="utf-8")
        self.assertEqual(_ci_shards(), [1, 2, 3, 4, 5, 6])
        self.assertIn("--shard ${{ matrix.shard }} --of 6", text)
        self.assertNotIn("--of 4", text)


if __name__ == "__main__":
    unittest.main()
