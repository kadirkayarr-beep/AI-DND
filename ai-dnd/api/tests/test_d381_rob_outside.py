"""G3.5: a walk out of town that also robs a townsman is asked, not walked (D-381); the rob verb is its own step
(D-382); "birine" is no name (D-222); the money text filters keep paragraph breaks (D-330)."""

from __future__ import annotations

import unittest
from typing import Any

import grounded_action
import living_world
import pocket
import town_knowledge
from api.tests import test_front_failed_fallback as failed

LINE = "Şehrin dışına gidiyorum ve Zivanel'i soyuyorum."
PARAGRAPHS = "Kesene bakıyorsun. Bir şey yok.\n\nKapıya yürüyorsun. Dışarısı soğuk."


class TestRobOutside(unittest.IsolatedAsyncioTestCase):
    # The failed-reading table's helpers only: its own tests are not run again here.
    world: Any
    session: Any
    asyncSetUp = failed.FailedReading.asyncSetUp
    asyncTearDown = failed.FailedReading.asyncTearDown
    campaign_with_npc = failed.FailedReading.campaign_with_npc
    open_job = failed.FailedReading.open_job
    line = failed.FailedReading.line
    routes = failed.FailedReading.routes
    begin = failed.FailedReading.begin
    lose_the_reading = failed.FailedReading.lose_the_reading

    async def asked_not_walked(self, seed):
        await self.begin(seed=seed)
        here = self.world["location"]
        self.lose_the_reading()
        done = await self.line(LINE)
        self.assertEqual(self.world["location"], here)
        self.assertIn("kasabada mı", done["narration"])
        self.assertIn("Zivanel", done["narration"])

    async def test_a_walk_out_that_robs_a_townsman_asks_if_he_is_in_town_12(self):
        await self.asked_not_walked(12)

    async def test_a_walk_out_that_robs_a_townsman_asks_if_he_is_in_town_27(self):
        await self.asked_not_walked(27)

    async def test_a_walk_out_that_robs_a_townsman_asks_if_he_is_in_town_32(self):
        await self.asked_not_walked(32)

    async def test_robbing_a_townsman_is_a_step_of_its_own(self):
        await self.begin(seed=12)
        alone = grounded_action.plan(self.session, "Zivanel'i soyuyorum.")["steps"]
        self.assertEqual([s["verb"] for s in alone], ["rob"])
        both = grounded_action.plan(self.session, LINE)["steps"]
        self.assertEqual([s["verb"] for s in both], ["go", "rob"])

    def test_someone_is_no_typo_of_a_name(self):
        self.assertEqual(grounded_action._token_match_quality("birina", "birine"), 0)
        self.assertGreater(grounded_action._token_match_quality("zivanel", "zivanil"), 0)  # a real typo still matches

    def test_a_softened_alias_is_still_the_alias(self):
        # D-652: "ulak" typed "ulağa" (the last consonant softens before a vowel)
        self.assertTrue(living_world._alias_in_text("ulak", "ulağa sesleniyorum"))
        self.assertTrue(living_world._alias_in_text("kitap", "kitaba bakıyorum"))
        self.assertFalse(living_world._alias_in_text("ulak", "ulu adama sesleniyorum"))

    def test_a_short_alias_does_not_soften_into_another_word(self):
        self.assertFalse(living_world._alias_in_text("at", "Adımı söylüyorum"))
        self.assertFalse(living_world._alias_in_text("ok", "oğlana bakıyorum"))
        self.assertTrue(living_world._alias_in_text("at", "ata bakıyorum"))

    def test_the_money_filters_keep_the_paragraph_break(self):
        text = "Kesene bakıyorsun. Yüz altın veriyor.\n\nKapıya yürüyorsun. Dışarısı soğuk."
        for made in (
            town_knowledge.without_unbacked_money(text),
            town_knowledge._without_handing(text),
            town_knowledge._without_other_sum(text, 5),
            pocket.without_said(text, "kapi"),
            grounded_action._dedupe_sentences(PARAGRAPHS),
        ):
            self.assertIn("\n\n", made)


if __name__ == "__main__":
    unittest.main()
