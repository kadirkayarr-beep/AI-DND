"""C4: D-334 beer price said once, D-265 coin-ask roll visible beside the turn's own skill check, D-680 rescue intent."""
import re
import unittest
from unittest.mock import patch

import game
from api.tests import test_counter_keep_change as keep
from api.tests import test_coin_ask_persuasion as coin
from adventure import play

__all__ = ["BeerPriceSaidOnce", "CoinRollBesideOwnCheck", "RescueIntent"]


class BeerPriceSaidOnce(keep.KeepChangeHttp):
    async def test_beer_offer_says_the_price_once(self):
        out = await self.utter('bir bira alayim')
        self.assertEqual(len(re.findall(r'\b4\b', out['narration'])), 1, out['narration'])


for _name in dir(keep.KeepChangeHttp):
    if _name.startswith('test') and _name not in BeerPriceSaidOnce.__dict__:
        setattr(BeerPriceSaidOnce, _name, None)


class CoinRollBesideOwnCheck(coin.Ask):
    def _ask(self, own_action):
        result = {"action": own_action}
        self.enterContext(patch("game._session", return_value=self.s))
        fake = {"skill": "Persuasion", "ability": "charisma", "dice": 14, "modifier": 2, "proficiency_bonus": 0,
                "expertise": False, "advantage": False, "disadvantage": False,
                "resolution": {"action_id": "a", "resolution_id": "r"}, "total": 16, "dc": 15, "result": "BAŞARILI"}
        with patch("game.perform_skill_check", return_value=fake):
            return game._settle_spoken_commitment(
                self.w, self.npc("guest"), "bana biraz para ver hadi", {"kind": "give", "amount_cp": 5},
                "Al bakalım.", persuade=game._coin_persuasion(result))

    def test_the_roll_that_decided_money_is_told_when_the_turn_has_its_own_check(self):
        settled = self._ask("skill_check")
        self.assertIn("İkna", settled["note"])
        self.assertIn("16", settled["note"])
        self.assertIn("15", settled["note"])

    def test_a_talk_turn_shows_the_roll_as_its_card_not_as_a_line(self):
        settled = self._ask("dialogue")
        self.assertNotIn("İkna", settled["note"])


class RescueIntent(unittest.TestCase):
    def test_rescue_phrases_match(self):
        for text in ("onu gizlice kaçırıyorum", "onu kaçır", "gizlice çıkar", "esiri kaçırmayı deniyorum"):
            self.assertTrue(play._is_stealth_rescue(play._fold(text)), text)

    def test_an_attack_that_contains_the_root_is_not_a_rescue(self):
        for text in ("kaçırdığı çocuk için haydutlara saldırıyorum", "bizi kaçıran adama kılıç saplıyorum",
                     "kaçıranlara saldırıyorum"):
            self.assertFalse(play._is_stealth_rescue(play._fold(text)), text)
