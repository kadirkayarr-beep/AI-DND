"""D-277/D-284 (wave 3b A5): which words of a coin line name a parcel, read straight off `_coin_not_parcel`. No campaign
starts here: the person and the job are plain records, so no town seed is involved."""
from __future__ import annotations

import unittest
from unittest.mock import patch

import front_proposal
import game
import money_owner
import world_threads
from adventure import dialogue_jobs

_PERSON = {"id": "tuna", "name": "Tuna"}


def _job(noun):
    return {"thread_id": "t", "quest_id": "q", "item_noun": noun, "status": "accepted", "type": "errand",
            "recipient_npc_id": "tuna"}


class CoinLineParcelWordsTests(unittest.TestCase):
    def coin_not_parcel(self, noun, line, item_id=None):
        job = _job(noun)
        with (patch.object(world_threads, "deliveries_to", lambda world, person: [job]),
              patch.object(world_threads, "late_parcels", lambda world, person: []),
              patch.object(world_threads, "parcel_thread", lambda world, item: job),
              patch.object(dialogue_jobs, "holds_parcel", lambda world, thread: True),
              patch.object(money_owner, "current", lambda session: None)):
            return game._coin_not_parcel(None, {}, _PERSON, item_id, line)

    def test_d277_a_root_prefix_of_an_unrelated_word_is_no_parcel(self):
        for noun, line in (("iade takımı", "paket servis yok mu, neyse bahşiş veriyorum"),
                           ("yol kapanışı duyurusu", "herkese duyuruyorum, bahşiş veriyorum"),
                           ("yol kapanışı duyurusu", "duyuruyorum, bahşiş veriyorum")):
            with self.subTest(line=line):
                self.assertTrue(self.coin_not_parcel(noun, line))

    def test_d277_a_softened_or_possessive_word_still_names_the_parcel(self):
        # no hand-over verb in the lines: only the stem reading (word_stems) can name the parcel
        for noun, line in (("iade eşyası", "eşyayı al, bu da bahşişin"),
                           ("iade kitabı", "kitap al, bu da bahşişin"),
                           ("iade kitabı", "kitabı al, bu da bahşişin"),
                           ("yol kapanışı duyurusu", "duyurusunu al, bu da bahşişin")):
            with self.subTest(line=line):
                self.assertFalse(self.coin_not_parcel(noun, line))

    def test_d277_the_names_own_words_are_no_money(self):
        self.assertTrue(front_proposal.says_money("gümüş takımı getirdim"))
        self.assertFalse(front_proposal.says_money("gümüş takımı getirdim", outside={"gumus", "takim"}))
        self.assertTrue(front_proposal.says_money("gümüş takımı getirdim, bahşiş", outside={"gumus", "takim"}))

    def test_d277_a_begging_line_that_orders_al_is_no_question(self):
        self.assertTrue(front_proposal.names_coin("şu 5 bakırı al, ne olur"))
        self.assertFalse(front_proposal.names_coin("sana 5 bakır versem ne olur"))

    def test_d284_a_plain_hand_over_beside_a_money_clause_is_the_hand_over(self):
        for line in ("teslim ediyorum, para istemiyorum", "getirdim, para istemiyorum"):
            with self.subTest(line=line):
                self.assertFalse(self.coin_not_parcel("iade takımı", line))

    def test_d284_a_bare_give_verb_or_a_question_is_no_hand_over(self):
        for line in ("Tuna, sana veriyorum, bahşişin olsun", "bunu sana veriyorum, bahşiş", "5 bakır, sana veriyorum",
                     "al, veriyorum, bahşiş", "sana bırakıyorum, bahşiş olarak", "gereci de mi getirdin? bahşiş",
                     "getirdim mi? bahşiş"):
            with self.subTest(line=line):
                self.assertTrue(self.coin_not_parcel("iade takımı", line))

    def test_d284_a_tip_alone_is_still_no_hand_over(self):
        for line in ("bahşiş veriyorum", "sana küçük bir hediye veriyorum", "biraz harçlık veriyorum"):
            with self.subTest(line=line):
                self.assertTrue(self.coin_not_parcel("iade takımı", line))


if __name__ == "__main__":
    unittest.main()
