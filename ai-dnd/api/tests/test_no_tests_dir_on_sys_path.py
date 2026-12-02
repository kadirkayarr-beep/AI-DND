"""D-356: no test module may put api/tests itself on sys.path (it would let a test file shadow a real module)."""
from __future__ import annotations

import ast
import os
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent


def _value(node: ast.AST, file: Path, env: dict):
    """Evaluate a path-building expression (Path, os.path, __file__, str, names set earlier); None if it cannot be."""
    namespace = {"__builtins__": {}, "Path": Path, "os": os, "str": str, "__file__": str(file), **env}
    try:
        return eval(ast.unparse(node), namespace)
    except (SyntaxError, NameError, AttributeError, TypeError, IndexError, ValueError, KeyError, OSError):
        return None


def _assigned_paths(tree: ast.AST, file: Path) -> dict:
    env: dict = {}
    for node in ast.walk(tree):  # simple assignments, in source order
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            value = _value(node.value, file, env)
            if value is not None:
                env[node.targets[0].id] = value
    return env


def _is_sys_path_call(node: ast.AST) -> bool:
    return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("insert", "append")
            and ast.unparse(node.func.value) == "sys.path" and bool(node.args))


def tests_dir_inserts(source: str, file: Path) -> list[int]:
    """Lines of `sys.path.insert/append(...)` calls whose path argument resolves to api/tests."""
    tree = ast.parse(source)
    env = _assigned_paths(tree, file)
    lines = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _is_sys_path_call(node):
            value = _value(node.args[-1], file, env)
            if value is not None and Path(str(value)).resolve() == TESTS_DIR:
                lines.append(node.lineno)
    return lines


class NoTestsDirOnSysPathTests(unittest.TestCase):
    def test_no_test_module_puts_its_own_directory_on_sys_path(self):
        offenders = {}
        for path in sorted(TESTS_DIR.glob("*.py")):
            if path == Path(__file__).resolve():
                continue
            lines = tests_dir_inserts(path.read_text(encoding="utf-8"), path)
            if lines:
                offenders[path.name] = lines
        self.assertEqual(offenders, {})

    def test_the_scan_sees_the_shapes_that_would_shadow_a_module(self):
        for expr in ("Path(__file__).parent", "Path(__file__).resolve().parent", "os.path.dirname(os.path.abspath(__file__))"):
            with self.subTest(expr=expr):
                src = f"import sys\nHERE = {expr}\nsys.path.insert(0, str(HERE))\n"
                self.assertEqual(tests_dir_inserts(src, TESTS_DIR / "test_x.py"), [3])
        ok = "import sys\nsys.path.insert(0, str(Path(__file__).resolve().parents[2]))\n"
        self.assertEqual(tests_dir_inserts(ok, TESTS_DIR / "test_x.py"), [])
