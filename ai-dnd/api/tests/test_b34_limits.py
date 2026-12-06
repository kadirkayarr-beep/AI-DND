"""B34: D-278 shown-gear gaps, D-318 bounded regexes on player input, D-627 chunked body limit."""
from __future__ import annotations

import time
import unittest
from types import SimpleNamespace

import httpx

import bold_acts
import local_dialogue
from api.tests import test_campaign_api as campaigns
from api.tests.town_seed import fixed_town

TOWN_SEED = 8420


def _told(text: str) -> SimpleNamespace:
    return SimpleNamespace(recent_dm_narrations=[text])


class ShownGearTests(unittest.TestCase):
    def test_a_gone_weapon_is_not_shown(self):
        for text in ("Duvarda mızrak çalınmış.", "Mızrak çoktan alınmış.", "Mızrağı götürmüşler.", "Mızrak kaybolmuş.",
                     "Mızrak eksik.", "Mızrağın yerinde yeller esiyor."):
            with self.subTest(text=text):
                self.assertIsNone(bold_acts._shown(_told(text), "Mızrak"))

    def test_a_held_weapon_with_a_hic_is_still_shown_and_a_rack_is_shown(self):
        for text in ("Hiç kıpırdamadan mızrağını tutuyor.", "Duvarda bir mızrak asılı."):
            with self.subTest(text=text):
                self.assertEqual(bold_acts._shown(_told(text), "Mızrak"), text)

    def test_a_place_id_with_a_bar_is_split_from_the_right(self):
        world = {"location": "a|b", bold_acts.SHOWN_GEAR_MADE: ["a|b|mizrak"]}
        self.assertTrue(bold_acts._place_used_its_showing(world))
        self.assertFalse(bold_acts._place_used_its_showing({**world, "location": "a"}))


class BoundedInputTests(unittest.TestCase):
    def test_hostile_4000_character_input_ends_in_time(self):
        for text in ("a" * 4000, "Adım Ali" + " " * 4000 + "x", "adımı söylüyorum" + " " * 4000 + "!"):
            start = time.perf_counter()
            bold_acts._NOT_NOW.search(text)
            local_dialogue.explicit_player_name_disclosure(text)
            self.assertLess(time.perf_counter() - start, 0.05, text[:12])


class ChunkedBodyTests(unittest.IsolatedAsyncioTestCase):
    http: httpx.AsyncClient  # set by the borrowed asyncSetUp

    asyncSetUp = campaigns.CampaignApiTests.asyncSetUp
    asyncTearDown = campaigns.CampaignApiTests.asyncTearDown

    async def test_a_chunked_body_over_the_limit_is_413_and_a_small_one_is_not(self):
        async def body(size: int):
            yield b'{"name": "Small"'
            for _ in range(size // 10_000):
                yield b" " * 10_000
            yield b"}"

        headers = {"Content-Type": "application/json"}
        with fixed_town(self, TOWN_SEED):
            big = await self.http.post("/api/campaigns", content=body(300_000), headers=headers)
        self.assertEqual(big.status_code, 413, big.text)
        self.assertEqual(big.json()["detail"]["code"], "request_too_large")
        with fixed_town(self, TOWN_SEED):
            small = await self.http.post("/api/campaigns", content=body(0), headers=headers)
        self.assertEqual(small.status_code, 200, small.text)
