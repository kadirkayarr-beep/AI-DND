"""D-666: `surface.py --write` runs where `ollama` is missing (the gate venv)."""
from __future__ import annotations

import importlib
import inspect
import sys
import types
import typing
import unittest
from pathlib import Path
from unittest.mock import patch


class TestSurfaceWriteWithoutOllama(unittest.TestCase):
    """The game is not changed; the tool stands in a bare module for the package."""

    @classmethod
    def setUpClass(cls) -> None:
        """Load the tool the way test_engine_surface does."""
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
        cls.surface = importlib.import_module("engine_split.surface")

    def test_a_missing_ollama_gets_a_bare_module(self) -> None:
        """An import error for ollama leaves an empty module under that name."""
        surface = self.surface
        with patch.dict(sys.modules), patch.object(
                surface.importlib, "import_module", side_effect=ImportError("ollama")):
            sys.modules.pop("ollama", None)
            surface.provide_missing_ollama()
            self.assertIsInstance(sys.modules["ollama"], types.ModuleType)
            self.assertFalse(hasattr(sys.modules["ollama"], "chat"))

    def test_an_installed_ollama_is_left_alone(self) -> None:
        """When the import works the module stays as it is."""
        surface = self.surface
        installed = types.ModuleType("ollama")
        with patch.dict(sys.modules, {"ollama": installed}), patch.object(
                surface.importlib, "import_module"):
            surface.provide_missing_ollama()
            self.assertIs(sys.modules["ollama"], installed)


class TestSignatureTextIsVersionStable(unittest.TestCase):
    """K26: 3.12/3.13 print `typing.Any`, 3.14 prints `Any`; the lock text is one."""

    @classmethod
    def setUpClass(cls) -> None:
        """Load the tool the way test_engine_surface does."""
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
        cls.surface = importlib.import_module("engine_split.surface")

    def test_a_both_renderings_give_one_text(self) -> None:
        """The older and the 3.14 rendering of one annotation give the same text."""
        norm = self.surface.normal_annotation_text
        older = "(*, gate: dict[str, typing.Any] | None) -> typing.Any"
        newer = "(*, gate: dict[str, Any] | None) -> Any"
        self.assertFalse(norm(older) != norm(newer))
        self.assertFalse(norm(older) != newer)

    def test_b_a_real_annotation_change_still_differs(self) -> None:
        """Only the module prefix of Any goes; another type or name stays."""
        norm = self.surface.normal_annotation_text
        a, b = norm("(x: dict[str, typing.Any])"), norm("(x: dict[str, int])")
        self.assertFalse(a == b)
        self.assertFalse(norm("(x: mylib.typing.Any)") != "(x: mylib.typing.Any)")
        self.assertFalse(norm("(x: typing.AnyStr)") != "(x: typing.AnyStr)")

    def test_c_normal_signature_uses_it(self) -> None:
        """A callable whose signature holds typing.Any gives the bare text."""
        text = self.surface.normal_signature(_AnySample())
        self.assertFalse(text != "(gate: dict[str, Any] | None) -> Any")


class _AnySample:
    """A callable with real (not postponed) annotations, as 3.12 and 3.14 print them."""

    __signature__ = inspect.Signature(
        [inspect.Parameter("gate", inspect.Parameter.POSITIONAL_OR_KEYWORD,
                           annotation=dict[str, typing.Any] | None)],
        return_annotation=typing.Any,
    )

    def __call__(self, gate: object) -> object:
        """Never called."""
        return gate


if __name__ == "__main__":
    unittest.main()
