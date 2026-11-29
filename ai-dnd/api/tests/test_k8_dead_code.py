"""K8: dead code stays deleted (D-653, D-601 remainder)."""

from __future__ import annotations

import ast
import unittest
from pathlib import Path

import bold_acts
import equipment_economy
import game
import narration_claims
import timed_gameplay
import world_reactions

ROOT = Path(__file__).resolve().parents[2]


def _top_level_functions(relative: str) -> set[str]:
    tree = ast.parse((ROOT / relative).read_text(encoding="utf-8"))
    return {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}


class DeadCodeStaysDeletedTests(unittest.TestCase):
    """Names removed as dead code stay removed."""

    def test_removed_names_are_gone(self) -> None:
        """Removed names are gone."""
        removed = (
            (bold_acts, "remembers"),
            (game, "calculate_attack_bonus"),
            (equipment_economy, "COIN_VALUES"),
            (timed_gameplay, "PACE_FEET_PER_MINUTE"),
            (world_reactions, "_TOOK_THE_BRIBE"),
            (world_reactions, "_REFUSED_THE_BRIBE"),
            (narration_claims, "fallback_sentence"),
        )
        for module, name in removed:
            with self.subTest(name=name):
                self.assertFalse(hasattr(module, name))

    def test_removed_script_functions_are_gone(self) -> None:
        """Removed script functions are gone."""
        removed = (
            ("acceptance_test.py", "check_contradiction"),
            ("live_integration_test.py", "print_result"),
            ("scripts/engine_split/cut_block.py", "_split"),
            ("game_parts/character_rules.py", "calculate_attack_bonus"),
        )
        for relative, name in removed:
            with self.subTest(name=name):
                self.assertNotIn(name, _top_level_functions(relative))


if __name__ == "__main__":
    unittest.main()
