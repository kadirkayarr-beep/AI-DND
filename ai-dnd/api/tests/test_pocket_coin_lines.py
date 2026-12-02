"""Wave 3 G3.1 purse-sentence and money-text edges: D-285, D-288, D-289, D-287, D-291 (D-286 deferred: English).

Both ways: a line that tells coin the engine did not move leaves; a line that only looks like it stays.
No real model is called; rolls are injected. Purse tests need no campaign; roll tests use the coin_ask fixture.
"""

from __future__ import annotations

import unittest

import game
import front_proposal
import pocket
from api.tests import test_d5_money_text as d5


__all__ = ("PurseLines", "WonRollLines")  # named so the dead-code scan sees the test classes used


class PurseLines(unittest.TestCase):
    def setUp(self):
        self.s = game.create_session(seed=7)
        self.s.world_state["currency"] = {"player": 10}

    def check(self, lines, goes):
        for line in lines:
            with self.subTest(line=line):
                self.assertEqual(pocket.without_false_purse(line, self.s.world_state), "" if goes else line)

    def test_leaving_coin_goes(self):  # D-285 'bırakıyor', D-288 'ekli' is no metal look, D-289 'altından'
        self.check(("Kesene 5 bakır bırakıyor.", "Kesene beş gümüş ekli.", "Kesenin altından on bakır çıkıyor."), True)

    def test_denied_or_unrelated_stays(self):
        self.check(("Kesene 5 bakır bırakmıyor.", "Masanın altından on bakır çıkıyor.",
                    "Kesene gümüş yüzüklü bir el bakıyor.", "Kesenin altını yokluyorsun, sonra gidiyorsun."), False)


class WonRollLines(d5.LostRoll):
    def spoken(self, line, **kw):
        return self.reply(f"Hmm. {line} Yolun açık olsun.", **kw)["spoken"]

    def test_other_sums_leave_a_won_roll(self):  # D-289 English / bare giving, D-287 the same sum said twice, D-291
        for line in ("Here, take twenty gold.", "Yirmi altın senin.", "Al, birkaç gold.", "Al, on bakır, on bakır daha."):
            with self.subTest(line=line):
                self.setUp()
                self.assertEqual(self.spoken(line, success=True), "Hmm. Yolun açık olsun.")

    def test_price_talk_and_moved_sum_stay(self):
        for line in ("Yirmi altın eder bu kılıç.", "On bakır uzatıyor.", "Al, on bakır."):
            with self.subTest(line=line):
                self.setUp()
                self.assertEqual(self.spoken(line, success=True), f"Hmm. {line} Yolun açık olsun.")

    def test_a_handing_that_is_not_the_first_word_leaves(self):  # D-291
        self.assertEqual(self.spoken("Hayır demem, al şu parayı."), "Hmm. Yolun açık olsun.")
        self.setUp()
        self.assertEqual(self.spoken("Hayır demem, ama yolun açık olsun."), "Hmm. Hayır demem, ama yolun açık olsun. Yolun açık olsun.")

    def test_later_clause_and_yours_edges_stay(self):  # D-291 / D-289 review: price talk, refusals, place talk
        for line in ("Ekmek iki bakır, buyur.", "Yok, işte.", "Bu altın senin değil.", "Tezgahın altında senin için bir şey yok.",
                     "Here.", "On altın senin neyine?"):
            for success in (False, True):
                with self.subTest(line=line, success=success):
                    self.setUp()
                    self.assertEqual(self.spoken(line, success=success), f"Hmm. {line} Yolun açık olsun.")

    def test_one_and_a_half_copper_is_one_and_zero_moves_nothing(self):  # D-289 requested sums
        self.assertEqual(front_proposal._coin_said(["bir", "bucuk", "bakir"]), 1)
        self.assertEqual(self.reply("Al bakalım.", success=True, text="Bana bir buçuk bakır ver")["moved"], 1)
        self.setUp()
        settled = self.reply("Al bakalım.", success=True, text="Bana 0 bakır ver")
        self.assertEqual((settled["moved"], self.w["currency"]["player"]), (0, 500))
