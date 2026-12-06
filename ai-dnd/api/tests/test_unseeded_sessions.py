"""Every test that builds a game session pins its dice (D-393).

``game.create_session()`` without a seed gives the session an unseeded ``rng``: any
roll in the test is random, which is how a test turns into a flake. Pass ``seed=``
(the engine's own argument). A session made by a ``SessionManager``
(``POST /api/game/sessions``, ``create_campaign``, a reload) is the same: build the
manager with ``seeded_manager`` from ``api.tests.town_seed``, or give it a
``session_factory`` that passes ``seed=``. The live scripts (``live_*``) play a real
model and are not part of the suite.
"""

from __future__ import annotations

import ast
import tempfile
import unittest
from pathlib import Path
from typing import TypeGuard

ROOT = Path(__file__).resolve().parents[2]
ENGINE_NAMES = {"game", "engine", "live_engine"}
MANAGER = "SessionManager"
# The POST routes that make a session or a campaign.
SESSION_ROUTES = ("/api/game/sessions", "/api/campaigns")
FUNCTIONS = ast.FunctionDef | ast.AsyncFunctionDef


def _is_unseeded_session(node: ast.AST) -> TypeGuard[ast.Call]:
    if not isinstance(node, ast.Call):
        return False
    if not (isinstance(node.func, ast.Attribute) and node.func.attr == "create_session"):
        return False
    receiver = node.func.value
    return (isinstance(receiver, ast.Name) and receiver.id in ENGINE_NAMES
            and not node.args and not any(k.arg == "seed" for k in node.keywords))


def _test_paths(root: Path) -> list[Path]:
    paths = sorted((root / "api" / "tests").rglob("*.py"))
    return [path for path in paths if not path.name.startswith("live_")]


def _where(root: Path, path: Path, line: int) -> str:
    return f"{path.relative_to(root).as_posix()}:{line}"


def unseeded_sessions(root: Path) -> list[str]:
    """Name ``"<posix path>:<line>"`` of each unseeded ``<engine>.create_session()``."""
    return [_where(root, path, node.lineno) for path in _test_paths(root)
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
            if _is_unseeded_session(node)]


def _leaf(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    return node.attr if isinstance(node, ast.Attribute) else None


def _passes_seed(node: ast.AST) -> bool:
    return any(isinstance(call, ast.Call) and any(k.arg == "seed" for k in call.keywords)
               for call in ast.walk(node))


def _manager_classes(trees: list[ast.Module]) -> set[str]:
    """Name ``SessionManager`` and each test class that inherits from one of these."""
    names = {MANAGER}
    classes = [n for tree in trees for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
    while True:
        more = {c.name for c in classes if any(_leaf(b) in names for b in c.bases)}
        if more <= names:
            return names
        names |= more


def _modules(
    root: Path, paths: list[Path], trees: list[ast.Module],
) -> dict[str, ast.Module]:
    return {".".join(path.relative_to(root).with_suffix("").parts): tree
            for path, tree in zip(paths, trees, strict=True)}


def _import_origins(tree: ast.Module) -> dict[str, str]:
    """Map each bound name in ``tree`` to its dotted origin (``import a.b as x``: a.b)."""
    origins = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            origins.update({a.asname: a.name for a in node.names if a.asname})
        elif isinstance(node, ast.ImportFrom):
            origins.update({a.asname or a.name: f"{node.module}.{a.name}"
                            for a in node.names})
    return origins


def _all_seed(tree: ast.Module | None, name: str) -> bool:
    definitions = [n for n in ast.walk(tree or ast.Module([], []))
                   if isinstance(n, FUNCTIONS) and n.name == name]
    return bool(definitions) and all(_passes_seed(d) for d in definitions)


def _factory_is_seeded(
    factory: ast.AST, tree: ast.Module, modules: dict[str, ast.Module],
) -> bool:
    """Tell if the factory passes ``seed=``: a lambda, or a function that does.

    The function (every definition of that name) is found in this module, in the
    module it is imported from, or as ``self.name`` in this module.
    """
    origins = _import_origins(tree)
    if isinstance(factory, ast.Lambda):
        return _passes_seed(factory.body)
    if isinstance(factory, ast.Name):
        module, _, name = origins.get(factory.id, "").rpartition(".")
        return _all_seed(tree, factory.id) or _all_seed(modules.get(module), name)
    if isinstance(factory, ast.Attribute) and isinstance(factory.value, ast.Name):
        base = factory.value.id
        module = tree if base in {"self", "cls"} else modules.get(origins.get(base, ""))
        return _all_seed(module, factory.attr)
    return False


def _has_seeded_factory(
    call: ast.Call, tree: ast.Module, modules: dict[str, ast.Module],
) -> bool:
    factories = [k.value for k in call.keywords if k.arg == "session_factory"]
    factories = factories or call.args[:1]
    return bool(factories) and _factory_is_seeded(factories[0], tree, modules)


def _posts_to_a_session_route(scope: ast.AST) -> bool:
    return any(isinstance(n, ast.Call) and _leaf(n.func) == "post" and n.args
               and isinstance(n.args[0], ast.Constant)
               and n.args[0].value in SESSION_ROUTES
               for n in ast.walk(scope))


def _app_without_manager(node: ast.Call) -> bool:
    given = [k.value for k in node.keywords if k.arg == "session_manager"]
    return not given or (isinstance(given[0], ast.Constant) and given[0].value is None)


def _app_scopes(tree: ast.Module) -> dict[int, ast.AST]:
    """Map each node to the function around it (or the loose code of the module)."""
    loose = ast.Module(
        [n for n in tree.body if not isinstance(n, FUNCTIONS | ast.ClassDef)], [])
    scopes: dict[int, ast.AST] = {id(n): loose for n in ast.walk(loose)}
    for function in [n for n in ast.walk(tree) if isinstance(n, FUNCTIONS)]:
        scopes.update({id(n): function for n in ast.walk(function)})
    return scopes


def _unseeded_in(
    tree: ast.Module, classes: set[str], modules: dict[str, ast.Module],
) -> list[int]:
    scopes = _app_scopes(tree)
    lines = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = _leaf(node.func)
        bare = name in classes and not _has_seeded_factory(node, tree, modules)
        own_manager = (name == "create_app" and _app_without_manager(node)
                       and _posts_to_a_session_route(scopes.get(id(node), tree)))
        if bare or own_manager:
            lines.append(node.lineno)
    return lines


def unseeded_managers(root: Path) -> list[str]:
    """List ``"<posix path>:<line>"`` of each unseeded manager-made-session source.

    Flagged: a ``SessionManager`` (or subclass) built without a ``session_factory``
    that passes ``seed=`` (see ``_factory_is_seeded``); and a ``create_app()`` with no
    ``session_manager`` in a function that posts to a session route
    (``/api/game/sessions``, ``/api/campaigns``): the app then makes its own manager.
    """
    paths = _test_paths(root)
    trees = [ast.parse(path.read_text(encoding="utf-8")) for path in paths]
    classes = _manager_classes(trees)
    modules = _modules(root, paths, trees)
    return [_where(root, path, line) for path, tree in zip(paths, trees, strict=True)
            for line in _unseeded_in(tree, classes, modules)]


PLANTED = {
    "test_planted.py": [
        "import game", "a = game.create_session()", "b = game.create_session(seed=5)",
        "c = game.create_session(5)", "d = self.create_session()"],
    "live_planted.py": ["import game", "e = game.create_session()", "f = SessionManager()"],
    "helper_planted.py": [
        "import game", "from api.session_manager import SessionManager",
        "class PlantedManager(SessionManager):", "    pass", "def seeded_scene():",
        "    return game.create_session(seed=3)", "def plain_scene():",
        "    return other.create_session()"],
    "test_managers_planted.py": [
        "import api.tests.helper_planted as helper",
        "from api.tests.helper_planted import seeded_scene",
        "def plain_scene():", "    return other.create_session(seed=9)",
        "a = SessionManager()", "b = SessionManager(campaign_store=store)",
        "c = PlantedManager(campaign_store=store)",
        "d = SessionManager(session_factory=other.create_session)",
        "e = SessionManager(session_factory=lambda: other.create_session(seed=4))",
        "f = SessionManager(session_factory=seeded_scene)",
        "g = m.SessionManager(session_factory=helper.plain_scene)",
        "h = SessionManager(session_factory=plain_scene)",
        "i = SessionManager(lambda: other.create_session())",
        "j = seeded_manager(campaign_store=store)",
        "k = SessionManager(session_factory=helper.seeded_scene)"],
    "test_app_planted.py": [
        "app = create_app()", "client.post('/api/game/sessions', json={})",
        "ok = create_app(session_manager=manager)",
        "none = create_app(session_manager=None)"],
    "test_routes_planted.py": [
        "app = create_app()", "client.get('/api/game/sessions')",
        "client.post('/api/game/sessions/1/turn')", "def test_one():",
        "    app = create_app()", "    client.post('/api/campaigns')",
        "def test_two():", "    app = create_app()"],
}
PLANTED_FINDS = (
    ["api/tests/test_planted.py:2"],
    ["api/tests/test_app_planted.py:1", "api/tests/test_app_planted.py:4",
     *(f"api/tests/test_managers_planted.py:{line}" for line in (5, 6, 7, 8, 11, 13)),
     "api/tests/test_routes_planted.py:5"],
)


class UnseededSessionsTests(unittest.TestCase):
    def test_the_scan_knows_each_form(self) -> None:
        """Flag each unseeded session, and each manager or app that makes one."""
        with tempfile.TemporaryDirectory() as directory:
            tests = Path(directory) / "api" / "tests"
            tests.mkdir(parents=True)
            for name, lines in PLANTED.items():
                (tests / name).write_text("\n".join(lines) + "\n", encoding="utf-8")
            found = (unseeded_sessions(Path(directory)),
                     unseeded_managers(Path(directory)))
        self.assertEqual(found, PLANTED_FINDS)

    def test_no_test_builds_a_session_with_random_dice(self) -> None:
        """Pass ``seed=`` to a session; build a manager with ``seeded_manager``."""
        found = (unseeded_sessions(ROOT), unseeded_managers(ROOT))
        self.assertEqual(found, ([], []))


if __name__ == "__main__":
    unittest.main()
