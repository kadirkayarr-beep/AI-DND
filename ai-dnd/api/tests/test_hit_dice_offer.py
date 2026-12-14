"""The Hit Dice offer in the game state (`character.hit_dice`): die, remaining, total and whether one can be spent NOW.

PHB 2024 Short Rest (PDF 372): the player spends Hit Dice after the rest, one at a time, and decides again after each roll.
The rest the player really uses is a turn ("Bir saat kısa dinleniyorum."), and a turn's reply carries no `effects.hit_dice`, so
the state itself says what `hit_dice.spend` would accept. Projection only: reading it changes nothing and saves nothing.
"""
from __future__ import annotations

import copy
import unittest
from unittest.mock import patch
from uuid import uuid4

from api.persistence.campaign_store import CampaignStore
from api.serializers import serialize_session_state
from api.session_manager import SessionManager
from api.tests import test_campaign_time as v1
from api.tests.auth_fixture import TEST_PLAYER
from api.tests.test_campaign_time import scene
from api.tests.test_campaign_time_edges import event
from api.tests.test_death_system import start_test_combat
from api.tests.test_roadmap_k07_hit_dice import fighter, sorcerer, spend
import hit_dice

SHORT_REST = "Bir saat kısa dinleniyorum."  # the Karakter page's button sends these words (rest-controls.tsx)


def shown(session):
    return serialize_session_state(session)["character"].get("hit_dice")


def rested(session):
    session.resolve_species_trait_action("short_rest")
    return session


def spend_is_accepted(session):
    """Whether the engine takes one die from this exact state; tried on a copy, so the state under test stays."""
    trial = copy.deepcopy(session)
    try:
        trial.resolve_species_trait_action("spend_hit_die")
    except ValueError:
        return False
    return True


class OfferAgreesWithSpend(unittest.TestCase):
    """`open` is true if and only if `spend` succeeds, case by case."""

    def check(self, session, is_open, **counts):
        offer = shown(session)
        self.assertIs(offer["open"], is_open, offer)
        self.assertIs(spend_is_accepted(session), is_open, "the engine does not agree with the offer")
        for key, value in counts.items():
            self.assertEqual(offer[key], value, offer)

    def test_open_after_a_finished_short_rest(self):
        self.check(rested(sorcerer(2)), True, die=6, remaining=2, total=2)

    def test_closed_before_any_rest(self):
        self.check(sorcerer(2), False, die=6, remaining=2, total=2)

    def test_stays_open_after_a_die_while_dice_remain(self):
        s = rested(sorcerer(2))
        spend(s, 1)
        self.assertLess(s.character["current_hp"], s.character["max_hp"])
        self.check(s, True, remaining=1, total=2)

    def test_closed_with_no_dice_left(self):
        s = rested(fighter())
        spend(s, 1)
        self.assertLess(s.character["current_hp"], s.character["max_hp"])
        self.check(s, False, remaining=0, total=1)

    def test_closed_at_full_hit_points(self):
        s = sorcerer(2)
        s.character["current_hp"] = s.character["max_hp"]
        self.check(rested(s), False, remaining=2)

    def test_closed_when_the_clock_moved(self):
        s = rested(fighter())
        s.advance_campaign_time(60, "explicit_wait")
        self.check(s, False, remaining=1)

    def test_closed_after_damage_or_other_healing(self):
        for delta in (-1, 1):
            with self.subTest(delta=delta):
                s = rested(fighter())
                s.character["current_hp"] += delta
                self.check(s, False)

    def test_closed_in_combat(self):
        s = rested(fighter())
        start_test_combat(s)
        self.check(s, False)

    def test_closed_while_dead_or_unconscious(self):
        for change in ({"player_combat_status": "dead"}, {"player_combat_status": "unconscious"}, {"dead": True}, {"hp": 0}):
            with self.subTest(change=change):
                s = rested(fighter())
                if "player_combat_status" in change:
                    s.world_state["player_combat_status"] = change["player_combat_status"]
                elif "dead" in change:
                    s.ensure_death_state()["dead"] = True
                else:  # 0 Hit Points with the window's own record agreeing: only the 0 itself refuses
                    s.character["current_hp"] = s.character["hit_dice"]["hp"] = 0
                self.check(s, False)

    def test_an_interrupted_long_rest_of_an_hour_offers_the_dice_and_an_interrupted_short_rest_does_not(self):
        late = fighter()
        event(late, "rest-stop", 3700, 5400, behavior="FORCED", summary="Binadan çıkman gerekiyor.")
        late.resolve_species_trait_action("long_rest")
        self.check(late, True, remaining=1)
        short = fighter()
        event(short, "rest-stop", 1200, 1800, behavior="FORCED", summary="Binadan çıkman gerekiyor.")
        short.resolve_species_trait_action("short_rest")
        self.check(short, False, remaining=1)

    def test_a_finished_long_rest_returns_the_dice_and_offers_nothing(self):
        s = rested(sorcerer(2))
        spend(s, 1)
        s.resolve_species_trait_action("long_rest")
        self.check(s, False, remaining=2, total=2)


class ReadingOnly(unittest.TestCase):
    def test_reading_the_offer_changes_neither_the_character_nor_the_world_nor_the_dice(self):
        for make in (lambda: rested(fighter()), fighter, lambda: sorcerer(2)):
            s = make()
            before = copy.deepcopy((s.character, s.world_state, s.rng.getstate()))
            with patch("hit_dice.open_window", side_effect=AssertionError("a reading opened the window")):
                first, second = shown(s), shown(s)
            self.assertEqual(first, second)
            self.assertEqual((s.character, s.world_state, s.rng.getstate()), before)

    def test_a_character_that_never_rested_gets_no_saved_record_from_the_reading(self):
        s = scene()
        self.assertNotIn("hit_dice", s.character)
        self.assertEqual(shown(s), {"die": 10, "remaining": 1, "total": 1, "open": False})
        self.assertNotIn("hit_dice", s.character)

    def test_the_projection_is_the_published_schema_and_stays_optional(self):
        from api.tests.test_contract_parity import _property_names, _schema
        self.assertEqual(set(shown(scene())), _property_names("HitDiceOffer"))
        self.assertEqual(set(_schema("HitDiceOffer")["required"]), _property_names("HitDiceOffer"))
        self.assertNotIn("hit_dice", _schema("GameCharacter")["required"])

    def test_a_class_without_a_hit_die_has_no_offer(self):
        s = scene()
        s.character["class"] = "Commoner"
        import hit_dice
        self.assertIsNone(hit_dice.projection(s))


class SpendReply(unittest.TestCase):
    def test_the_reply_names_the_constitution_modifier_beside_the_die(self):
        s = rested(sorcerer(2))
        effects = spend(s, 1)["effects"]
        con = s.character["modifiers"]["constitution"]
        self.assertEqual((effects["dice"], effects["modifier"], effects["healing"]), ([1], con, max(1, 1 + con)))


class OfferOverHttp(unittest.IsolatedAsyncioTestCase):
    """The whole path the player walks. The town is pinned by the borrowed set-up (`default_town`, TOWN_SEED)."""
    asyncSetUp = v1.ClockApiTests.asyncSetUp
    asyncTearDown = v1.ClockApiTests.asyncTearDown

    def hurt(self):
        session = self.manager.get(self.sid).game_session
        session.character["current_hp"] = 3
        return session

    async def turn(self, message):
        action = str(uuid4())
        reply = await self.http.post(f"/api/game/sessions/{self.sid}/turn", json={"message": message, "action_id": action})
        self.assertEqual(reply.status_code, 200, reply.text)
        return action, reply.json()["state"]["character"]["hit_dice"]

    async def offer(self):
        reply = await self.http.get(f"/api/game/sessions/{self.sid}/state")
        self.assertEqual(reply.status_code, 200, reply.text)
        return reply.json()["character"]["hit_dice"]

    async def spend(self, expected=200):
        reply = await self.http.post(f"/api/game/sessions/{self.sid}/species-actions",
                                     json={"action": "spend_hit_die", "action_id": str(uuid4())})
        self.assertEqual(reply.status_code, expected, reply.text)
        return reply.json()

    async def test_the_rest_button_then_the_offer_then_a_spend_then_the_state_again(self):
        session = self.hurt()
        self.assertEqual(await self.offer(), {"die": 10, "remaining": 1, "total": 1, "open": False})
        _, after_rest = await self.turn(SHORT_REST)
        self.assertEqual(after_rest, {"die": 10, "remaining": 1, "total": 1, "open": True})
        self.assertEqual(await self.offer(), after_rest)
        with patch.object(session.rng, "randint", return_value=2):
            spent = await self.spend()
        con = session.character["modifiers"]["constitution"]
        self.assertEqual((spent["result"]["effects"]["dice"], spent["result"]["effects"]["modifier"]), ([2], con))
        self.assertEqual(spent["result"]["effects"]["healing"], max(1, 2 + con))
        self.assertEqual(spent["state"]["character"]["hit_dice"], {"die": 10, "remaining": 0, "total": 1, "open": False})
        self.assertEqual(await self.offer(), spent["state"]["character"]["hit_dice"])
        await self.spend(expected=409)

    async def test_a_typed_rest_offers_the_dice_too(self):
        self.hurt()
        _, after_rest = await self.turn("1 saat kısa dinleniyorum")
        self.assertTrue(after_rest["open"])

    async def test_the_offer_survives_a_load_of_the_save_and_can_be_spent_there(self):
        self.hurt()
        await self.turn(SHORT_REST)
        restarted = SessionManager(session_factory=scene, campaign_store=CampaignStore(self.store.path, bound_principal=TEST_PLAYER))
        _, record, *_ = restarted.resume_campaign(self.created["campaign_id"])
        loaded = record.game_session
        self.assertEqual(shown(loaded), {"die": 10, "remaining": 1, "total": 1, "open": True})
        self.assertTrue(spend_is_accepted(loaded))

    async def test_undoing_the_rest_takes_the_offer_away(self):
        self.hurt()
        # The undo point of a turn is the state before it; the injury above is put there by a turn of its own.
        await self.turn("1 saat bekliyorum")
        rest, after_rest = await self.turn(SHORT_REST)
        self.assertTrue(after_rest["open"])
        undone = await self.http.post(f"/api/game/sessions/{self.sid}/undo",
                                      json={"action_id": str(uuid4()), "target_action_id": rest})
        self.assertEqual(undone.status_code, 200, undone.text)
        self.assertEqual(await self.offer(), {"die": 10, "remaining": 1, "total": 1, "open": False})
        await self.spend(expected=409)

    async def test_a_spent_die_closes_the_undo_of_the_rest_as_the_page_says(self):
        # D-188, unchanged here: a species action writes no undo point and ends the one of the turn before it.
        session = self.hurt()
        await self.turn("1 saat bekliyorum")
        rest, _ = await self.turn(SHORT_REST)
        await self.spend()
        before = copy.deepcopy((session.character["current_hp"], session.character["hit_dice"]))
        refused = await self.http.post(f"/api/game/sessions/{self.sid}/undo",
                                       json={"action_id": str(uuid4()), "target_action_id": rest})
        self.assertEqual(refused.status_code, 409, refused.text)
        self.assertEqual((session.character["current_hp"], session.character["hit_dice"]), before)

    async def test_the_next_turn_that_takes_time_closes_the_offer(self):
        self.hurt()
        await self.turn(SHORT_REST)
        _, after_wait = await self.turn("1 saat bekliyorum")
        self.assertEqual(after_wait, {"die": 10, "remaining": 1, "total": 1, "open": False})


class PlayerSentencesSayCanZari(unittest.TestCase):
    """The page calls the die "can zarı"; the engine's own sentences the player reads say the same, not "Hit Point Dice"."""

    def test_the_receipt_message_and_every_refusal_use_the_pages_word(self):
        s = rested(fighter())
        message = spend(s, 5)["message"]
        self.assertIn("can zarı", message)
        self.assertNotIn("Hit Point", message)
        refusals = []
        s.character["current_hp"] = s.character["max_hp"]
        refusals.append(hit_dice.spend_refusal(s))
        spent = rested(fighter())
        spend(spent, 1)
        refusals.append(hit_dice.spend_refusal(spent))
        dead = rested(fighter())
        dead.character["current_hp"] = 0
        refusals.append(hit_dice.spend_refusal(dead))
        start_test_combat(spent)
        with self.assertRaises(ValueError) as in_combat:
            spend(spent, 2)
        refusals.append(str(in_combat.exception))
        self.assertTrue(all(refusals), refusals)
        for text in refusals:
            self.assertNotIn("Hit Point", text, text)
        self.assertIn("Ölü ya da bilinçsiz karakter can zarı harcayamaz.", refusals)
        self.assertIn("Harcanabilecek can zarı kalmadı.", refusals)
        self.assertIn("Çatışma sırasında can zarı harcanamaz.", refusals)


if __name__ == "__main__":
    unittest.main()
