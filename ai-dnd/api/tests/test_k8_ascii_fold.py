"""K8 (D-658): the two Turkish folds share one accent-fold step."""

from __future__ import annotations

import unittest

import game

SAMPLE = "İstanbul’un KAPISI`nda Dükkâncı, hâlâ ÇIRAĞI: Şükrü'nün 'ığ' î û!"


class AsciiFoldTests(unittest.TestCase):
    """Both folds keep their output over the shared step."""

    def test_shared_step_folds_letters_and_keeps_punctuation(self) -> None:
        """Shared step folds letters and keeps punctuation."""
        self.assertEqual(
            game.ascii_fold(SAMPLE),
            "istanbul’un kapisi`nda dukkanci, hala ciragi: sukru'nun 'ig' i u!",
        )

    def test_keep_punctuation_drops_only_apostrophes(self) -> None:
        """Keep punctuation drops only apostrophes."""
        self.assertEqual(
            game._fold_keep_punctuation(SAMPLE),
            "istanbulun kapisinda dukkanci, hala ciragi: sukrunun ig i u!",
        )

    def test_typo_fold_turns_every_mark_into_a_space(self) -> None:
        """Typo fold turns every mark into a space."""
        self.assertEqual(
            game._normalize_turkish_typos(SAMPLE),
            "istanbul un kapisi nda dukkanci hala ciragi sukru nun ig i u",
        )


if __name__ == "__main__":
    unittest.main()
