"""C4: D-334 beer price said once, D-265 coin-ask roll visible beside the turn's own skill check, D-680 rescue intent."""
import copy
import re
import unittest
from unittest.mock import patch

import game
from api.tests import test_counter_keep_change as keep
from api.tests import test_coin_ask_persuasion as coin
from api.tests import test_counter_tip as tip
from adventure import play

__all__ = ["BeerPriceSaidOnce", "BeerPriceWithTipSaidOnce", "CoinRollBesideOwnCheck", "RescueIntent", "ResolveHalfImportsAlone", "OneTurnOneAdvance"]


class BeerPriceSaidOnce(keep.KeepChangeHttp):
    async def test_beer_offer_says_the_price_once(self):
        out = await self.utter('bir bira alayim')
        self.assertEqual(len(re.findall(r'\b4\b', out['narration'])), 1, out['narration'])


for _name in dir(keep.KeepChangeHttp):
    if _name.startswith('test') and _name not in BeerPriceSaidOnce.__dict__:
        setattr(BeerPriceSaidOnce, _name, None)


class BeerPriceWithTipSaidOnce(unittest.TestCase):
    def test_the_price_tip_total_line_is_the_only_place_the_price_is_said(self):
        session = game.create_session(seed=1)
        tip.tavern(session)
        reply = tip.open_offer(session)
        assert reply is not None
        said = reply["narration"]
        self.assertEqual(len(re.findall(r"\b4\b", said)), 1, said)
        self.assertNotIn("Kaç tane", said)
        self.assertTrue(said.endswith(tip.TIP_SAID), said)


class CoinRollBesideOwnCheck(coin.Ask):
    def _ask(self, own_action):
        result = {"action": own_action}
        self.enterContext(patch("game._session", return_value=self.s))
        fake = {"skill": "Persuasion", "ability": "charisma", "dice": 14, "modifier": 2, "proficiency_bonus": 0,
                "expertise": False, "advantage": False, "disadvantage": False,
                "resolution": {"action_id": "a", "resolution_id": "r"}, "total": 16, "dc": 15, "result": "BAŞARILI"}
        with patch("game.perform_skill_check", return_value=fake):
            settled = game._settle_spoken_commitment(
                self.w, self.npc("guest"), "bana biraz para ver hadi", {"kind": "give", "amount_cp": 5},
                "Al bakalım.", persuade=game._coin_persuasion(result))
        assert settled is not None
        return settled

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
        for text in ("onu gizlice kaçırıyorum", "onu kaçır", "gizlice çıkar", "esiri kaçırmayı deniyorum",
                     "esiri kaçırmaya çalışıyorum", "onu buradan kaçıracağım", "kızı kaçırıp çıkıyorum",
                     "esiri kaçıralım", "kaçırıyoruz onu", "kimseyi vurmadan onu kaçırıyorum",
                     "kimseyi öldürmeden onu kaçırıyorum", "dövüşmeden onu gizlice kaçırıyorum"):
            self.assertTrue(play._is_stealth_rescue(play._fold(text)), text)

    def test_an_attack_that_contains_the_root_is_not_a_rescue(self):
        for text in ("kaçırdığı çocuk için haydutlara saldırıyorum", "bizi kaçıran adama kılıç saplıyorum",
                     "kaçıranlara saldırıyorum", "bizi kaçıran adam kim"):
            self.assertFalse(play._is_stealth_rescue(play._fold(text)), text)


class ResolveHalfImportsAlone(unittest.TestCase):
    def test_the_resolution_module_imports_before_weapon_attack(self):
        import importlib
        import sys
        names = ("weapon_attack", "weapon_attack_resolve")
        saved = {name: sys.modules.pop(name) for name in names if name in sys.modules}
        try:
            importlib.import_module("weapon_attack_resolve")
        finally:
            for name in names:
                sys.modules.pop(name, None)
            sys.modules.update(saved)


class OneTurnOneAdvance(keep.KeepChangeHttp):
    """D-334: a player line is one turn; the exact-coin and keep-change lines used to close two."""
    def turn(self):
        return self.world.get('flags', {}).get('turn_index', 0)

    async def test_the_exact_coin_line_moves_the_turn_by_one(self):
        await self.utter('bir bira alayim')
        before, purse = self.turn(), copy.deepcopy(self.world['currency'])
        await self.utter('barmene 4 bakir veriyorum', 4, False, economic_intent='gift', deal='tip')
        self.assertEqual(self.turn() - before, 1)
        self.assertEqual(self.world['currency'], purse)  # the card only prepares; no coin moved

    async def test_the_keep_change_line_moves_the_turn_by_one(self):
        await self.utter('bir bira alayim')
        before, purse = self.turn(), copy.deepcopy(self.world['currency'])
        await self.utter('5 bakir koyuyorum, ustu kalsin', 5, True)
        self.assertEqual(self.turn() - before, 1)
        self.assertEqual(self.world['currency'], purse)


for _name in dir(keep.KeepChangeHttp):
    if _name.startswith('test') and _name not in OneTurnOneAdvance.__dict__:
        setattr(OneTurnOneAdvance, _name, None)
