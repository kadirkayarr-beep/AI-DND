"""K8 (D-658): the two Turkish folds share one accent-fold step."""

from __future__ import annotations

import unittest

import game

SAMPLE = "İstanbul’un KAPISI`nda Dükkâncı, hâlâ ÇIRAĞI: Şükrü'nün 'ığ' î û!"


class AsciiFoldTests(unittest.TestCase):
    def test_shared_step_folds_letters_and_keeps_punctuation(self):
        self.assertEqual(
            game._ascii_fold(SAMPLE),
            "istanbul’un kapisi`nda dukkanci, hala ciragi: sukru'nun 'ig' i u!",
        )

    def test_keep_punctuation_drops_only_apostrophes(self):
        self.assertEqual(
            game._fold_keep_punctuation(SAMPLE),
            "istanbulun kapisinda dukkanci, hala ciragi: sukrunun ig i u!",
        )

    def test_typo_fold_turns_every_mark_into_a_space(self):
        self.assertEqual(
            game._normalize_turkish_typos(SAMPLE),
            "istanbul un kapisi nda dukkanci hala ciragi sukru nun ig i u",
        )


if __name__ == "__main__":
    unittest.main()
