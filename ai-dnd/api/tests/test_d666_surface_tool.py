"""D-666: `surface.py --write` runs where `ollama` is missing (the gate venv)."""
from __future__ import annotations

import importlib
import sys
import types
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


if __name__ == "__main__":
    unittest.main()
