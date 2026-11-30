"""Tests for the cut tool (scripts/engine_split/cut_block.py) and its check (cut_check.py)."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import textwrap
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from engine_split import cut_block, cut_check  # noqa: E402

GAME = '''import game_parts
from game_parts.turn import run, LIMIT
_PART_MODULES = ("game_parts.narration", "game_parts.turn")
'''


def _write_tree(root: Path, source: str) -> None:
    (root / "game_parts").mkdir(parents=True, exist_ok=True)
    (root / "game.py").write_text(GAME, encoding="utf-8")
    (root / "game_parts" / "__init__.py").write_text("", encoding="utf-8")
    (root / "game_parts" / "turn.py").write_text(source, encoding="utf-8")
    (root / "census.json").write_text(json.dumps({"targets": {}}), encoding="utf-8")


def _run_cut(root: Path, **kw) -> tuple[int, str]:
    """Run cut_block.main on the tree under root; returns (exit code, stderr)."""
    argv = ["--file", str(root / "game_parts" / "turn.py"), "--function", kw.get("function", "run"),
            "--anchor", kw["anchor"], "--helper", kw.get("helper", "_cut"),
            "--part", str(root / "game_parts" / "turn_cuts.py"), "--census", str(root / "census.json")]
    if "occurrence" in kw:
        argv += ["--occurrence", str(kw["occurrence"])]
    if "sub_anchor" in kw:
        argv += ["--sub-anchor", kw["sub_anchor"]]
    if "sub_occurrence" in kw:
        argv += ["--sub-occurrence", str(kw["sub_occurrence"])]
    if "report" in kw:
        argv += ["--report", str(kw["report"])]
    err = io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
        code = cut_block.main(argv)
    return code, err.getvalue()


def _call(root: Path, expr: str) -> str:
    """Evaluate `expr` against the fixture tree under root and return its repr (or the error line).

    The parts are exec'd in-process (the guarded test runner allows no subprocess): `game` is a stand-in module that
    collects every name the parts define, as game.py's re-exports do.
    """
    fake = types.ModuleType("game")
    saved = sys.modules.get("game")
    sys.modules["game"] = fake
    try:
        spaces = {}
        for path in sorted((root / "game_parts").glob("*.py")):
            ns = {"__name__": f"fixture.{path.stem}"}
            exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), ns)
            spaces[path.stem] = ns
            fake.__dict__.update({k: v for k, v in ns.items() if not k.startswith("__")})
    finally:
        if saved is None:
            del sys.modules["game"]
        else:
            sys.modules["game"] = saved
    try:
        return repr(eval(expr, {"turn": types.SimpleNamespace(**spaces["turn"])}))
    except Exception as exc:
        return f"ERROR {type(exc).__name__}: {exc}"


class CutToolCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "cut"
        self.base = Path(self._tmp.name) / "base"

    def cut(self, source: str, **kw):
        source = textwrap.dedent(source).lstrip("\n")
        if "LIMIT" not in source:
            source = source.replace("import game\n", "import game\n\nLIMIT = 3\n", 1)
        self.source = source
        _write_tree(self.base, source)
        _write_tree(self.root, source)
        return _run_cut(self.root, **kw)

    def turn(self) -> str:
        return (self.root / "game_parts" / "turn.py").read_text(encoding="utf-8")

    def part(self) -> str:
        return (self.root / "game_parts" / "turn_cuts.py").read_text(encoding="utf-8")

    def same_behaviour(self, *calls: str) -> None:
        for expr in calls:
            self.assertEqual(_call(self.root, expr), _call(self.base, expr), expr)

    def assert_refused(self, source, reason, **kw):
        code, err = self.cut(source, **kw)
        self.assertEqual(code, 2, err)
        self.assertIn(f"REFUSED {reason}", err)
        self.assertFalse((self.root / "game_parts" / "turn_cuts.py").exists())  # a refusal writes nothing
        self.assertEqual(self.turn(), self.source)


class ClassATests(CutToolCase):
    SRC = '''
        import game

        LIMIT = 3


        def run(a, b):
            base = 1
            if a > b:
                big = a - b
                small = b
            else:
                big = 0
                small = a
            return base + big + small
    '''

    def test_class_a_block_becomes_a_call_and_a_helper(self):
        code, err = self.cut(self.SRC, anchor="if a > b:", helper="_split")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.turn(), textwrap.dedent('''
            import game

            LIMIT = 3


            def run(a, b):
                base = 1
                big, small = game._split(a=a, b=b)
                return base + big + small
        ''').lstrip("\n"))
        self.assertEqual(self.part(), textwrap.dedent('''
            import game


            def _split(*, a, b):
                if a > b:
                    big = a - b
                    small = b
                else:
                    big = 0
                    small = a
                return big, small
        ''').lstrip("\n"))
        game = (self.root / "game.py").read_text(encoding="utf-8")
        self.assertIn("from game_parts.turn_cuts import _split\n", game)
        self.assertIn('_PART_MODULES = ("game_parts.narration", "game_parts.turn", "game_parts.turn_cuts")', game)
        self.same_behaviour("turn.run(3, 1)", "turn.run(1, 3)")

    def test_a_turn_py_constant_gets_the_game_prefix(self):  # Review Focus 4
        src = '''
            import game
            import re

            LIMIT = 3


            def run(a):
                tail = 0
                if a > LIMIT:
                    tail = len(re.findall("x", "xx"))
                return tail
        '''
        code, err = self.cut(src, anchor="if a > LIMIT:")
        self.assertEqual(code, 0, err)
        part = self.part()
        self.assertIn("if a > game.LIMIT:", part)  # LIMIT is a turn.py constant the new part does not bind
        self.assertIn("import re\n", part)         # a plain import of the source file is copied
        self.assertIn("def _cut(*, a, tail):", part)  # `tail` is bound before and only conditionally rebound
        self.same_behaviour("turn.run(5)", "turn.run(1)")

    def test_a_conditionally_rebound_output_is_also_an_input(self):  # Review Focus 1
        src = '''
            import game


            def run(c, x):
                npc_target = "old"
                if c:
                    npc_target = x
                return npc_target
        '''
        code, err = self.cut(src, anchor="if c:")
        self.assertEqual(code, 0, err)
        self.assertIn("def _cut(*, c, npc_target, x):", self.part())
        self.same_behaviour("turn.run(True, 'new')", "turn.run(False, 'new')")
        self.assertEqual(_call(self.root, "turn.run(False, 'new')"), "'old'")

    def test_a_conditionally_bound_input_is_refused(self):
        src = '''
            import game


            def run(c, x):
                if c:
                    seen = x
                if c:
                    return seen
                return None
        '''
        self.assert_refused(src, "conditional input seen", anchor="if c:", occurrence=2)

    def test_a_block_rebinding_a_captured_name_is_refused(self):
        src = '''
            import game


            def run(c):
                npc_target = "a"

                def finish():
                    return npc_target

                if c:
                    npc_target = "b"
                    seen = finish()
                return finish()
        '''
        self.assert_refused(src, "hazard npc_target", anchor="if c:")

    def test_a_hazard_through_a_closure_chain_is_refused(self) -> None:
        """A closure that a called closure calls reads the name too."""
        src = """
            import game


            def run(c):
                npc_target = "a"

                def resolution():
                    return npc_target

                def finish_turn():
                    return resolution()

                def rejection():
                    return finish_turn()

                if c:
                    npc_target = "b"
                    seen = rejection()
                return rejection()
        """
        self.assert_refused(src, "hazard npc_target", anchor="if c:")

    def test_more_than_five_outputs_is_refused(self):
        src = '''
            import game


            def run(c):
                if c:
                    a = 1
                    b = 2
                    d = 3
                    e = 4
                    f = 5
                    g = 6
                return a + b + d + e + f + g
        '''
        self.assert_refused(src, "6 outputs", anchor="if c:")

    def test_more_than_five_outputs_with_a_return_is_refused(self) -> None:  # class C keeps the output limit
        src = '''
            import game


            def run(c, x):
                if c:
                    a = 1
                    b = 2
                    d = 3
                    e = 4
                    f = 5
                    g = 6
                    if x:
                        return 5
                return a + b + d + e + f + g
        '''
        self.assert_refused(src, "6 outputs", anchor="if c:")

    def test_a_name_that_later_code_binds_before_reading_is_not_an_output(self) -> None:  # D-530 (a)
        src = '''
            import game


            def run(items, c):
                if c:
                    for k in items:
                        seen = k
                    out = 1
                else:
                    out = 0
                for k in items:
                    out += k
                return out
        '''
        code, err = self.cut(src, anchor="if c:")
        self.assertEqual(code, 0, err)
        self.assertIn("out = game._cut(c=c, items=items)\n", self.turn())
        self.same_behaviour("turn.run([], True)", "turn.run([1, 2], True)", "turn.run([1, 2], False)", "turn.run([], False)")

    def test_a_name_read_earlier_in_an_enclosing_loop_is_still_an_output(self) -> None:
        src = '''
            import game


            def run(items):
                last = 0
                out = 0
                for k in items:
                    out += last
                    if k:
                        last = k
                    else:
                        last = 0
                return out
        '''
        code, err = self.cut(src, anchor="if k:", sub_anchor="for k in items:")
        self.assertEqual(code, 0, err)
        self.assertIn("last = game._cut(k=k)\n", self.turn())
        self.same_behaviour("turn.run([])", "turn.run([1, 2, 0, 3])")

    def test_a_name_read_only_in_a_branch_that_cannot_follow_the_block_is_not_an_output(self) -> None:
        src = '''
            import game


            def run(c, d):
                if d:
                    if c:
                        mark = 1
                    else:
                        mark = 2
                    return "done"
                return mark if c else 0
        '''
        code, err = self.cut(src, anchor="if c:", sub_anchor="if d:")
        self.assertEqual(code, 0, err)
        self.assertNotIn("mark = game._cut", self.turn())
        self.same_behaviour("turn.run(True, True)", "turn.run(False, True)")

    def test_a_name_bound_in_a_try_whose_handlers_all_raise_is_not_a_conditional_input(self) -> None:  # D-530 (a)
        src = '''
            import game


            def run(c):
                try:
                    res = c + 1
                except BaseException:
                    raise
                if res:
                    val = res * 2
                else:
                    val = 0
                return val
        '''
        code, err = self.cut(src, anchor="if res:")
        self.assertEqual(code, 0, err)
        self.same_behaviour("turn.run(0)", "turn.run(-1)", "turn.run(4)")

    def test_a_name_bound_in_a_try_with_a_finally_only_is_not_a_conditional_input(self) -> None:  # D-530 (a)
        src = '''
            import game


            def run(c):
                try:
                    res = c + 1
                finally:
                    c = 0
                if res:
                    val = res * 2
                else:
                    val = 0
                return val
        '''
        code, err = self.cut(src, anchor="if res:")
        self.assertEqual(code, 0, err)
        self.same_behaviour("turn.run(0)", "turn.run(-1)", "turn.run(4)")

    def test_a_name_bound_in_a_try_whose_handler_falls_through_is_still_a_conditional_input(self) -> None:
        src = '''
            import game


            def run(c):
                try:
                    res = c + 1
                except TypeError:
                    pass
                if res:
                    val = res * 2
                else:
                    val = 0
                return val
        '''
        self.assert_refused(src, "conditional input res", anchor="if res:")

    def test_a_name_bound_only_in_a_branch_of_the_try_body_is_still_a_conditional_input(self) -> None:
        src = '''
            import game


            def run(c):
                try:
                    if c:
                        res = c + 1
                finally:
                    c = 0
                if res:
                    val = res * 2
                else:
                    val = 0
                return val
        '''
        self.assert_refused(src, "conditional input res", anchor="if res:")

    def test_a_name_read_after_a_loop_that_ends_in_break_is_still_an_output(self) -> None:  # K16 fix round
        src = '''
            import game


            def run(items):
                x = 1
                for i in items:
                    if i > 5:
                        x = i
                    break
                return x
        '''
        code, err = self.cut(src, anchor="if i > 5:", sub_anchor="for i in items:")
        self.assertEqual(code, 0, err)
        self.assertIn("x = game._cut(i=i, x=x)\n", self.turn())
        self.same_behaviour("turn.run([9])", "turn.run([2])", "turn.run([])")

    def test_a_name_stored_only_in_a_branch_of_a_finally_is_still_a_conditional_input(self) -> None:  # K16 fix round
        src = '''
            import game


            def run(a):
                if a > 3:
                    x = 5
                try:
                    a += 1
                finally:
                    if a:
                        x = 2
                return x
        '''
        self.assert_refused(src, "conditional input x", anchor="if a > 3:")

    def test_break_or_continue_leaving_the_block_is_refused(self):
        src = '''
            import game


            def run(items):
                for i in items:
                    if i:
                        continue
                    print(i)
                return 0
        '''
        self.assert_refused(src, "forbidden construct: break/continue", anchor="if i:", sub_anchor="for i in items:")

    def test_a_sub_anchor_cuts_inside_a_compound_statement(self):
        src = '''
            import game


            def run(items):
                total = 0
                for i in items:
                    if i:
                        total += i
                return total
        '''
        code, err = self.cut(src, anchor="if i:", sub_anchor="for i in items:")
        self.assertEqual(code, 0, err)
        self.assertIn("        total = game._cut(i=i, total=total)\n", self.turn())
        self.same_behaviour("turn.run([0, 1, 2, 3])")

    def test_a_statement_in_an_else_branch_is_found_and_cut(self):
        src = '''
            import game


            def run(items):
                total = 0
                for i in items:
                    if i > 1:
                        total += 1
                    else:
                        extra = i * 5
                        total += extra
                return total
        '''
        code, err = self.cut(src, anchor="extra = i * 5", sub_anchor="if i > 1:")
        self.assertEqual(code, 0, err)
        self.assertIn("            extra = game._cut(i=i)\n", self.turn())
        self.same_behaviour("turn.run([0, 1, 2, 3])")

    def test_an_elif_branch_is_never_offered_as_a_cut_statement(self):
        src = '''
            import game


            def run(i):
                if i > 5:
                    r = 1
                elif i > 2:
                    r = 2
                else:
                    r = 3
                return r
        '''
        code, err = self.cut(src, anchor="elif i > 2:", sub_anchor="if i > 5:")
        self.assertEqual(code, 2, err)
        self.assertEqual(self.turn(), self.source)

    def test_a_repeated_sub_anchor_needs_a_sub_occurrence(self):
        src = '''
            import game


            def run(items):
                total = 0
                for i in items:
                    if i:
                        total += 1
                for i in items:
                    if i:
                        total += 10
                return total
        '''
        code, err = self.cut(src, anchor="if i:", sub_anchor="for i in items:")
        self.assertEqual(code, 2)
        self.assertIn("sub-anchor", err)
        code, err = self.cut(src, anchor="if i:", sub_anchor="for i in items:", sub_occurrence=2)
        self.assertEqual(code, 0, err)
        self.assertIn("total += 1\n", self.turn())
        self.assertIn("        total = game._cut(i=i, total=total)\n", self.turn())
        self.same_behaviour("turn.run([0, 1, 2, 3])")

    def test_an_ambiguous_anchor_needs_an_occurrence(self):
        src = '''
            import game


            def run(c):
                x = 0
                if c:
                    x = 1
                if c:
                    x = 2
                return x
        '''
        self.assert_refused(src, "anchor 'if c:' is ambiguous", anchor="if c:")
        code, err = self.cut(src, anchor="if c:", occurrence=2)
        self.assertEqual(code, 0, err)
        self.same_behaviour("turn.run(True)", "turn.run(False)")

    def test_multi_line_strings_are_not_dedented(self):
        src = '''
            import game


            def run(c):
                text = ""
                if c:
                    text = """a
              b"""
                return text
        '''
        code, err = self.cut(src, anchor="if c:")
        self.assertEqual(code, 0, err)
        self.same_behaviour("turn.run(True)", "turn.run(False)")

    def test_a_nested_function_is_cut_with_the_enclosing_names_as_parameters(self):
        src = '''
            import game


            def run(c):
                seed = 4

                def inner(n):
                    acc = 0
                    if n > 1:
                        acc = n + seed
                    return acc

                return inner(c)
        '''
        code, err = self.cut(src, function="run.inner", anchor="if n > 1:")
        self.assertEqual(code, 0, err)
        self.assertIn("def _cut(*, acc, n, seed):", self.part())
        self.same_behaviour("turn.run(5)", "turn.run(0)")


class ClassBTests(CutToolCase):
    def test_class_b_block_returns_through_the_sentinel(self):
        src = '''
            import game


            def run(c):
                out = 0
                if c == 1:
                    return "one"
                out = 5
                return out
        '''
        code, err = self.cut(src, anchor="if c == 1:", helper="_first")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.turn(), textwrap.dedent('''
            import game

            LIMIT = 3


            def run(c):
                out = 0
                _exit = game._first(c=c)
                if _exit is not game._TURN_FALL_THROUGH:
                    return _exit
                out = 5
                return out
        ''').lstrip("\n"))
        self.assertIn("    return game._TURN_FALL_THROUGH\n", self.part())
        common = self.root / "game_parts" / "turn_cuts_common.py"
        self.assertEqual(common.read_text(encoding="utf-8"), "_TURN_FALL_THROUGH = object()\n")
        game = (self.root / "game.py").read_text(encoding="utf-8")
        self.assertIn("from game_parts.turn_cuts_common import _TURN_FALL_THROUGH\n", game)
        self.assertNotIn('"game_parts.turn_cuts_common"', game)  # no function in it: routing_audit R2
        self.same_behaviour("turn.run(0)", "turn.run(1)", "turn.run(2)")

    def test_a_second_class_b_cut_in_one_function_reuses_the_tool_exit_name(self):
        src = '''
            import game


            def run(c, d):
                if c == 1:
                    return "one"
                if d == 2:
                    return "two"
                return "end"
        '''
        code, err = self.cut(src, anchor="if d == 2:", helper="_second")
        self.assertEqual(code, 0, err)
        code, err = _run_cut(self.root, anchor="if c == 1:", helper="_first")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.turn().count("_exit = game._"), 2)
        self.same_behaviour("turn.run(1, 0)", "turn.run(0, 2)", "turn.run(0, 0)")

    def test_a_user_exit_name_blocks_a_class_b_cut(self):
        src = '''
            import game


            def run(c):
                _exit = c
                if c == 1:
                    return "one"
                return _exit
        '''
        self.assert_refused(src, "the function already uses the name _exit", anchor="if c == 1:")

    def test_bare_return_inside_a_b_block_is_not_fall_through(self):  # Review Focus 3
        src = '''
            import game


            def run(c):
                if c:
                    return
                return "end"
        '''
        code, err = self.cut(src, anchor="if c:")
        self.assertEqual(code, 0, err)
        self.same_behaviour("turn.run(True)", "turn.run(False)")
        self.assertEqual(_call(self.root, "turn.run(True)"), "None")


class ClassCTests(CutToolCase):
    SRC = '''
        import game


        def run(c, x):
            base = 1
            if c:
                val = base + c
                total = val * 2
                if x:
                    return "early " + str(val)
            else:
                val = 0
                total = 0
            return f"{val}/{total}"
    '''

    def test_class_c_block_returns_through_the_outputs_class(self) -> None:  # D-530 (a)
        code, err = self.cut(self.SRC, anchor="if c:", helper="_both")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.turn(), textwrap.dedent('''
            import game

            LIMIT = 3


            def run(c, x):
                base = 1
                _exit = game._both(base=base, c=c, x=x)
                if not isinstance(_exit, game._TurnOutputs):
                    return _exit
                (total, val) = _exit
                return f"{val}/{total}"
        ''').lstrip("\n"))
        self.assertIn("    return game._TurnOutputs((total, val))\n", self.part())
        self.assertIn('            return "early " + str(val)\n', self.part())  # the block's own return is untouched
        common = (self.root / "game_parts" / "turn_cuts_common.py").read_text(encoding="utf-8")
        self.assertIn("class _TurnOutputs(tuple):", common)
        game = (self.root / "game.py").read_text(encoding="utf-8")
        self.assertIn("from game_parts.turn_cuts_common import _TurnOutputs\n", game)
        self.same_behaviour("turn.run(0, 0)", "turn.run(0, 1)", "turn.run(2, 0)", "turn.run(2, 1)")
        self.assertEqual(_call(self.root, "turn.run(2, 1)"), "'early 3'")

    def test_a_block_that_returns_a_tuple_is_not_taken_for_outputs(self) -> None:  # D-530 (a)
        src = '''
            import game


            def run(c):
                if c:
                    val = 1
                    if c > 1:
                        return (val, 2)
                else:
                    val = 0
                return val
        '''
        code, err = self.cut(src, anchor="if c:")
        self.assertEqual(code, 0, err)
        self.same_behaviour("turn.run(0)", "turn.run(1)", "turn.run(2)")
        self.assertEqual(_call(self.root, "turn.run(2)"), "(1, 2)")

    def test_a_single_output_is_unpacked_from_the_class(self) -> None:  # D-530 (a)
        src = '''
            import game


            def run(c):
                if c:
                    val = 1
                    if c > 1:
                        return "early"
                else:
                    val = 0
                return val
        '''
        code, err = self.cut(src, anchor="if c:")
        self.assertEqual(code, 0, err)
        self.same_behaviour("turn.run(0)", "turn.run(1)", "turn.run(2)")
        self.assertIn("(val,) = _exit\n", self.turn())

    def test_a_user_exit_name_blocks_a_class_c_cut(self) -> None:
        src = self.SRC.replace("base = 1", "base = 1\n            _exit = 2")
        self.assert_refused(src, "the function already uses the name _exit", anchor="if c:")

    def test_a_second_class_c_cut_reuses_the_common_class(self) -> None:
        src = '''
            import game


            def run(c, d):
                if c:
                    a = 1
                    if c > 5:
                        return "c"
                else:
                    a = 0
                if d:
                    b = 2
                    if d > 5:
                        return "d"
                else:
                    b = 0
                return a + b
        '''
        code, err = self.cut(src, anchor="if d:", helper="_second")
        self.assertEqual(code, 0, err)
        code, err = _run_cut(self.root, anchor="if c:", helper="_first")
        self.assertEqual(code, 0, err)
        common = (self.root / "game_parts" / "turn_cuts_common.py").read_text(encoding="utf-8")
        self.assertEqual(common.count("class _TurnOutputs"), 1)
        self.same_behaviour("turn.run(0, 0)", "turn.run(1, 1)", "turn.run(9, 0)", "turn.run(0, 9)")

    def test_a_block_holding_earlier_tool_exits_never_takes_the_tool_exit_name_as_input_or_output(self) -> None:
        src = '''
            import game


            def run(c, d):
                if c:
                    if d == 2:
                        return "two"
                    a = 1
                else:
                    a = 0
                if d == 3:
                    return "three"
                return a
        '''
        code, err = self.cut(src, anchor="if d == 2:", sub_anchor="if c:", helper="_inner")
        self.assertEqual(code, 0, err)
        code, err = _run_cut(self.root, anchor="if d == 3:", helper="_later")
        self.assertEqual(code, 0, err)
        code, err = _run_cut(self.root, anchor="if c:", helper="_outer")
        self.assertEqual(code, 0, err)
        self.assertIn("def _outer(*, c, d):", self.part())
        self.assertIn("(a,) = _exit\n", self.turn())
        self.same_behaviour("turn.run(0, 0)", "turn.run(1, 2)", "turn.run(1, 3)", "turn.run(0, 3)", "turn.run(1, 0)")

    def test_cut_check_covers_a_class_c_cut(self) -> None:
        report = Path(self._tmp.name) / "report.json"
        code, err = self.cut(self.SRC, anchor="if c:", helper="_both", report=report)
        self.assertEqual(code, 0, err)
        rows = json.loads(report.read_text(encoding="utf-8"))["helpers"]
        self.assertEqual(rows[0]["class"], "C")
        self.assertEqual(cut_check.check(self.base, self.root, rows), [])
        path = self.root / "game_parts" / "turn_cuts.py"
        path.write_text(path.read_text(encoding="utf-8").replace("val * 2", "val * 3"), encoding="utf-8")
        self.assertTrue(any("not the cut block" in f for f in cut_check.check(self.base, self.root, rows)))

    def test_cut_check_reports_a_changed_class_c_tail_and_call_site(self) -> None:
        report = Path(self._tmp.name) / "report.json"
        code, err = self.cut(self.SRC, anchor="if c:", helper="_both", report=report)
        self.assertEqual(code, 0, err)
        rows = json.loads(report.read_text(encoding="utf-8"))["helpers"]
        path = self.root / "game_parts" / "turn_cuts.py"
        path.write_text(path.read_text(encoding="utf-8").replace("((total, val))", "((val, total))"), encoding="utf-8")
        self.assertTrue(any("final return" in f for f in cut_check.check(self.base, self.root, rows)))
        path = self.root / "game_parts" / "turn.py"
        path.write_text(path.read_text(encoding="utf-8").replace("not isinstance(_exit, game._TurnOutputs)", "False"),
                        encoding="utf-8")
        self.assertTrue(any("base function" in f for f in cut_check.check(self.base, self.root, rows)))


class ForbiddenTests(CutToolCase):
    def test_locals_globals_vars_yield_await_nonlocal_global_are_refused(self):
        cases = {
            "locals()": ("def", "if c:\n        seen = locals()"),
            "globals()": ("def", "if c:\n        seen = globals()"),
            "vars()": ("def", "if c:\n        seen = vars(c)"),
            "yield": ("def", "if c:\n        yield 1"),
            "await": ("async def", "if c:\n        seen = await c"),
            "nonlocal": ("def", "if c:\n        nonlocal seen\n        seen = 1"),
            "global": ("def", "if c:\n        global SEEN\n        SEEN = 1"),
        }
        for label, (kw, block) in cases.items():
            with self.subTest(label):
                src = f"import game\n\n\n{kw} run(c):\n    seen = 0\n    {block}\n    return seen\n"
                self.assert_refused(src, "forbidden construct", anchor="if c:")


    def test_del_of_a_name_in_a_block_is_refused(self):  # fix round 1
        src = "import game\n\n\ndef run(c):\n    seen = 1\n    if c:\n        del seen\n    return c\n"
        self.assert_refused(src, "forbidden construct", anchor="if c:")

    def test_a_def_or_lambda_output_is_refused(self):  # fix round 1: closure would bind the helper's locals
        for label, body in (("def", "def add(n):\n            return n + base"), ("lambda", "add = lambda n: n + base")):
            with self.subTest(label):
                src = (f"import game\n\n\ndef run(c):\n    base = 1\n    if c:\n        {body}\n"
                       "        base = 5\n    else:\n        add = None\n    return add(c) if add else base\n")
                self.assert_refused(src, "closure output", anchor="if c:")

    def test_a_block_calling_a_nonlocal_writer_is_refused(self):  # Task 3 fix round 1
        src = ("import game\n\n\ndef run(c):\n    spent = 0\n\n    def bump():\n        nonlocal spent\n        spent += 1\n\n"
               "    if c:\n        bump()\n        seen = spent\n    else:\n        seen = 0\n    return seen\n")
        self.assert_refused(src, "nonlocal-written input spent", anchor="if c:")

    def test_a_block_in_a_nested_def_calling_an_outer_nonlocal_writer_is_refused(self):  # Task 3 fix round 2
        src = ("import game\n\n\ndef run(c):\n    spent = 0\n\n    def bump():\n        nonlocal spent\n        spent += 1\n\n"
               "    def inner(c):\n        if c:\n            bump()\n            seen = spent\n        else:\n            seen = 0\n"
               "        return seen\n\n    return inner(c)\n")
        self.assert_refused(src, "nonlocal-written input spent", anchor="if c:", function="run.inner")

    def test_a_block_calling_a_nonlocal_writer_without_reading_its_name_is_cut(self):
        src = ("import game\n\n\ndef run(c):\n    spent = 0\n\n    def bump():\n        nonlocal spent\n        spent += 1\n\n"
               "    if c:\n        bump()\n    return spent\n")
        code, err = self.cut(src, anchor="if c:", helper="_go")
        self.assertEqual(code, 0, err)


class CutCheckTests(CutToolCase):
    SRC = '''
        import game


        def run(a, b):
            base = 1
            # keep the bigger one
            if a > b:
                big = a - b  # difference
                small = b
            else:
                big = 0
                small = a
            return base + big + small
    '''

    def cut_with_report(self) -> Path:
        report = Path(self._tmp.name) / "report.json"
        code, err = self.cut(self.SRC, anchor="if a > b:", helper="_split", report=report)
        self.assertEqual(code, 0, err)
        return report

    def check(self, report) -> list[str]:
        return cut_check.check(self.base, self.root, json.loads(report.read_text(encoding="utf-8"))["helpers"])

    def test_cut_check_reports_changed_0_for_a_clean_cut(self):
        report = self.cut_with_report()
        self.assertEqual(self.check(report), [])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cut_check.main(["--base-root", str(self.base), "--root", str(self.root), "--report", str(report)])
        self.assertEqual((code, out.getvalue().strip()), (0, "CHANGED 0"))

    def test_cut_check_reports_a_changed_statement(self):
        report = self.cut_with_report()
        path = self.root / "game_parts" / "turn_cuts.py"
        path.write_text(path.read_text(encoding="utf-8").replace("small = b", "small = b + 1"), encoding="utf-8")
        findings = self.check(report)
        self.assertTrue(any("not the cut block" in f for f in findings), findings)

    def test_cut_check_reports_a_lost_comment(self):
        report = self.cut_with_report()
        path = self.root / "game_parts" / "turn_cuts.py"
        path.write_text(path.read_text(encoding="utf-8").replace("  # difference", ""), encoding="utf-8")
        findings = self.check(report)
        self.assertTrue(any("comments" in f for f in findings), findings)

    def test_cut_check_reports_a_name_read_before_it_is_bound_after_the_cut(self) -> None:  # D-530 (a): a wrongly dropped output
        report = self.cut_with_report()
        rows = json.loads(report.read_text(encoding="utf-8"))["helpers"]
        self.assertEqual(rows[0]["outputs"], ["big", "small"])
        rows[0]["outputs"] = ["big"]
        turn = self.root / "game_parts" / "turn.py"
        turn.write_text(turn.read_text(encoding="utf-8").replace("big, small = game._split", "big = game._split"),
                        encoding="utf-8")
        part = self.root / "game_parts" / "turn_cuts.py"
        part.write_text(part.read_text(encoding="utf-8").replace("return big, small", "return big"), encoding="utf-8")
        findings = cut_check.check(self.base, self.root, rows)
        self.assertTrue(any("read before it is bound" in f for f in findings), findings)

    def test_cut_check_reports_a_changed_call_site(self):
        report = self.cut_with_report()
        path = self.root / "game_parts" / "turn.py"
        path.write_text(path.read_text(encoding="utf-8").replace("base = 1", "base = 2"), encoding="utf-8")
        findings = self.check(report)
        self.assertTrue(any("base function" in f for f in findings), findings)


if __name__ == "__main__":
    unittest.main()


class ShimLateBindingTests(unittest.TestCase):
    """Task 4: a lifted nested def stays a shim that reads the enclosing names at call time."""

    SHIM_AT_CALL = textwrap.dedent('''
        def _lifted(*, mode, flag):
            return (mode, flag)

        def run():
            mode = "early"
            def finish(flag):
                return _lifted(mode=mode, flag=flag)
            mode = "late"
            return finish(1)
    ''')
    SHIM_AT_DEF = SHIM_AT_CALL.replace("def finish(flag):", "def finish(flag, mode=mode):")

    def _result(self, source):
        ns = {}
        exec(source, ns)
        return ns["run"]()

    def test_shim_sees_names_rebound_after_its_def(self):
        self.assertEqual(self._result(self.SHIM_AT_CALL), ("late", 1))

    def test_a_shim_capturing_at_def_time_is_caught(self):
        self.assertNotEqual(self._result(self.SHIM_AT_DEF), ("late", 1))

    def test_real_finish_turn_is_a_shim_over_turn_finish(self):
        import ast
        turn = ast.parse((ROOT / "game_parts" / "turn.py").read_text(encoding="utf-8"))
        outer = next(n for n in turn.body if isinstance(n, ast.FunctionDef) and n.name == "_run_player_turn_internal")
        shim = next(n for n in ast.walk(outer) if isinstance(n, ast.FunctionDef) and n.name == "finish_turn")
        self.assertEqual(len(shim.body), 1)
        call = shim.body[0].value
        self.assertIsInstance(shim.body[0], ast.Return)
        self.assertEqual(ast.unparse(call.func), "game._finish_turn")
        self.assertFalse(call.args)
        self.assertTrue(all(isinstance(k.value, ast.Name) and k.value.id == k.arg for k in call.keywords))
        part = ast.parse((ROOT / "game_parts" / "turn_finish.py").read_text(encoding="utf-8"))
        lifted = next(n for n in part.body if isinstance(n, ast.FunctionDef) and n.name == "_finish_turn")
        params = {a.arg for a in lifted.args.args + lifted.args.kwonlyargs}
        self.assertEqual({k.arg for k in call.keywords}, params)
        self.assertIn("narration_model_calls", params)
        self.assertLess(lifted.end_lineno - lifted.lineno + 1, 151)


class TurnExitsLiftTests(unittest.TestCase):
    """Task 8: the four nested defs of _run_player_turn_internal live in game_parts/turn_exits.py."""

    @staticmethod
    def _funcs(path):
        import ast
        return ast.parse((ROOT / "game_parts" / path).read_text(encoding="utf-8"))

    def _outer_nested(self):
        import ast
        turn = self._funcs("turn.py")
        outer = next(n for n in turn.body if isinstance(n, ast.FunctionDef) and n.name == "_run_player_turn_internal")
        return {n.name: n for n in ast.walk(outer) if isinstance(n, ast.FunctionDef)}

    def test_the_validator_def_is_gone_from_the_turn(self):
        self.assertNotIn("validate_interaction_conversation", self._outer_nested())

    def test_the_remaining_nested_defs_are_one_line_shims(self):
        import ast
        nested = self._outer_nested()
        for name in ("procedural_entity_ids", "finish_conversation_rejection", "finish_conversation_resolution"):
            shim = nested[name]
            self.assertEqual(len(shim.body), 1, name)
            self.assertIsInstance(shim.body[0], ast.Return)
            call = shim.body[0].value
            self.assertEqual(ast.unparse(call.func), "game._" + name)
            if name == "procedural_entity_ids":  # the finish_turn shim passes this def on as a callable
                self.assertEqual([ast.unparse(a) for a in call.args], ["world_state"])
                continue
            self.assertFalse(call.args)
            self.assertTrue(all(isinstance(k.value, ast.Name) and k.value.id == k.arg for k in call.keywords))

    def test_the_lifted_helpers_exist_and_are_short(self):
        import ast
        part = self._funcs("turn_exits.py")
        found = {n.name: n for n in part.body if isinstance(n, ast.FunctionDef)}
        self.assertEqual(set(found), {"_procedural_entity_ids", "_validate_interaction_conversation",
                                      "_finish_conversation_rejection", "_finish_conversation_resolution",
                                      # Task 9a cuts (turn exits, first half)
                                      "_tx_attack_decision", "_tx_attack_hint_no_target",
                                      "_tx_attack_target_missing", "_tx_enemy_turns",
                                      "_tx_explicit_sword_drop", "_tx_location_query", "_tx_name_topic",
                                      "_tx_planned_direct", "_tx_player_down", "_tx_procedural_ids_before",
                                      "_tx_timed_sequence",
                                      # Task 9b cuts (turn exits, second half)
                                      "_tx_historical_name_query", "_tx_lore_gate", "_tx_npc_dialogue_route",
                                      "_tx_npc_query", "_tx_place_recommendation_safety_input",
                                      "_tx_quest_availability", "_tx_smalltalk_response",
                                      "_tx_supported_lore_response", "_tx_work_answer"})
        for fn in found.values():
            self.assertLess(fn.end_lineno - fn.lineno + 1, 151)

    def test_the_shop_guard_helpers_exist_and_are_short(self):
        import ast
        part = self._funcs("turn_shop_guards.py")
        found = {n.name: n for n in part.body if isinstance(n, ast.FunctionDef)}
        self.assertEqual(set(found), {"_tg_attack_findings_exit", "_tg_findings_text_exit", "_tg_hint_intent",
                                      "_tg_scene_plan", "_tg_shop_action_result", "_tg_shop_exit_a",
                                      "_tg_shop_exit_b", "_tg_shop_presence_exit", "_tg_shop_request_exit"})
        for fn in found.values():
            self.assertLess(fn.end_lineno - fn.lineno + 1, 151)

    def test_the_speech_helpers_exist_and_are_short(self):
        import ast
        part = self._funcs("turn_speech.py")
        found = {n.name: n for n in part.body if isinstance(n, ast.FunctionDef)}
        self.assertEqual(set(found), {"_ts_accepted_text", "_ts_conversation_check", "_ts_finalize_text",
                                      "_ts_parse_intent", "_ts_personal_answer_exit", "_ts_price_reply_commit",
                                      "_ts_speech_money", "_ts_speech_packet", "_ts_town_response",
                                      "_ts_witness_exit"})
        for fn in found.values():
            self.assertLess(fn.end_lineno - fn.lineno + 1, 151)

    def test_the_dispatch_step_helpers_exist_and_are_short(self):
        import ast
        part = self._funcs("turn_dispatch_steps.py")
        found = {n.name: n for n in part.body if isinstance(n, ast.FunctionDef)}
        self.assertEqual(set(found), {"_td_combat_mode", "_td_end_conversation", "_td_fallen_address", "_td_parcel_board", "_td_scene_plan_direct", "_td_strike_fallen"}
                         | self.G18_DISPATCH_CUTS)
        for fn in found.values():
            self.assertLess(fn.end_lineno - fn.lineno + 1, 151)

    # G1.8 (D-530): blocks cut out of _dispatch_player_turn with cut_block.py (cut_check CHANGED 0).
    # DK1.A: three more split out of _dpt_out_of_combat_commands to bring its radon rank back to B (gate growth fix).
    G18_DISPATCH_CUTS = {"_dpt_active_combat_response", "_dpt_adventure_scene", "_dpt_bag_read", "_dpt_ends_in_speech",
                         "_dpt_grounded_local_act", "_dpt_local_place_or_everyday",
                         "_dpt_equipment_economy", "_dpt_fallen_turn", "_dpt_flight",
                         "_dpt_free_dialogue", "_dpt_front_gate", "_dpt_front_step_read",
                         "_dpt_narrative_spell", "_dpt_native_exploration_command", "_dpt_natural_inventory_query",
                         "_dpt_out_of_combat_commands", "_dpt_owner_reply", "_dpt_run_in_action_scope",
                         "_dpt_run_without_action_id", "_dpt_stand_down", "_dpt_surrendered_spell_question",
                         "_dpt_validate_combat_request",
                         # K16 (D-530 a): cut with the class C tool, each proven by cut_check CHANGED 0
                         "_dpt_front_gate_unless_done", "_dpt_say_without_combat_action",
                         "_dpt_standing_offer_held_coin", "_dpt_economic_read_offer",
                         "_dpt_body_with_walk_off",
                         # K23: the two halves of _dpt_front_gate_unless_done, split to bring its radon rank back to B
                         "_dpt_front_gate_in_scope", "_dpt_answer_after_gate"}

    def test_procedural_entity_ids_reads_the_world_it_is_given(self):
        import game
        world = {"locations": {"a": {"id": "loc-a", "reality_layer": "PROCEDURAL_LOCAL_FICTION"},
                               "b": {"id": "loc-b", "reality_layer": "SRD"}},
                 "npcs": [{"id": "n1", "reality_layer": "PROCEDURAL_LOCAL_FICTION"}, {"id": "n2"}],
                 "shops": []}
        self.assertEqual(game._procedural_entity_ids(world), {"loc-a", "n1"})

    def test_a_rejection_finishes_through_the_given_finish_turn(self):
        import game
        seen = {}

        def finish_turn(result, narration, **kwargs):
            seen.update(result=result, kwargs=kwargs)
            return "done"

        out = game._finish_conversation_rejection(
            target={"id": "n1", "name": "Marek"}, finish_turn=finish_turn, player_input="merhaba")
        self.assertEqual(out, "done")
        self.assertEqual(seen["result"]["status"], "proposal_rejected")
        self.assertTrue(seen["kwargs"]["is_final"])
        self.assertEqual(seen["kwargs"]["safety_reason_code"], "INVALID_CONVERSATION_PROPOSAL")
