"""G1.2 (D-331 rest, D-335, D-333, D-299, D-297): vague places and persons, mis-owned lines, heard names.

The town is seed 4401 (barracks, market, workshop, harbor, smithy; no tavern, no archive)."""
import copy
import operator
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

import game
import grounded_action
import heard_rumours
import local_dialogue
import local_places
import npc_statements
from api.tests.test_arrival_wiring import _ArrivalApi

CITY = "fr:city:neverwinter"
FAILED_WALK = "yolu bulamıyorsun"
ASK = "Hangisine gidiyorsun?"
LORE = "söylentiler belirsiz"
KARA = "Kara Kuzgun"
SHORT = "Kara Kuzgun'a gidiyorum."
INN = "Kara Kuzgun Han"  # inn name used as a prefix of the heard one
HEARD = INN + "\u0131"  # the heard inn, whole
LIBRARY = "Kara Kuzgun Kütüphanesi"
ARCHIVE = "Kara Kuzgun Arşivi"
INNS = ("Pas Kazan", "Gümüş Kadeh")


class TestVaguePlaces(_ArrivalApi):
    TOWN_SEED = 4401

    async def asyncSetUp(self):
        await super().asyncSetUp()
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.enterContext(patch.dict(os.environ, {"AI_DND_ROUTE_LOG": str(Path(directory.name) / "routes.jsonl")}))

    def narration(self, reply):
        self.assertEqual(reply.status_code, 200, reply.text)
        return reply.json()["narration"]

    def town_places(self):
        world = self.session().world_state
        return {key: rec for key, rec in world["locations"].items()
                if isinstance(rec, dict) and rec.get("parent_location_id") == CITY}

    def speaker(self):
        world = self.session().world_state
        world["npcs"].append({"id": "npc_talker", "name": "Hadrik", "public_name": "Hadrik", "role": "Nöbetçi çavuş",
                              "reality_layer": "PROCEDURAL_LOCAL_FICTION", "relationship": "neutral",
                              "knowledge": [], "combat_status": "active", "current_hp": 12, "status": "active",
                              "memory": [], "location": world["location"]})
        return world["npcs"][-1]

    def hear_inn(self, name="Kara Kuzgun Hanı"):
        world = self.session().world_state
        npc = self.speaker()
        line = f"{npc['name']}, “Konaklamak istiyorsan {name}'na git, orada oda bulursun.” diye yanıtlıyor."
        npc_statements.record(world, npc, "Kalacak yer var mı?", line, turn=None)
        return npc

    def with_session(self, call):
        token = game._ACTIVE_SESSION.set(self.session())
        try:
            return call()
        finally:
            game._ACTIVE_SESSION.reset(token)

    async def test_listed_place_not_named_by_reading_walks_or_asks(self):
        world = self.session().world_state
        workshop = next(key for key, rec in self.town_places().items() if rec.get("place_kind") == "workshop")
        reply = await self.turn("Bakkala gidiyorum.", front={"kind": "go_to", "place_id": workshop})
        text = self.narration(reply)
        self.assertNotIn(FAILED_WALK, text)
        walked_to_named = world["location"] != CITY and world["location"] != workshop
        self.assertTrue(walked_to_named or ASK in text, (world["location"], text))
        self.assertNotEqual(world["location"], workshop)

    async def test_npc_named_inn_is_an_option(self):
        self.hear_inn()
        session = self.session()
        options = self.with_session(lambda: [c for c in grounded_action.candidates(session)
                                             if c["kind"] in {"place", "reference"}])
        named = self.with_session(lambda: grounded_action.worth_naming(
            session, "Anlattığı yoldan hana gitmeye çalışıyorum.", options))
        self.assertTrue(any("Kara Kuzgun" in o["label"] for o in named), [o["label"] for o in named])

    async def test_a_heard_place_the_narration_never_quoted_is_an_option(self):
        world = self.session().world_state
        npc = self.speaker()
        entry = heard_rumours.record_mention(
            game, world, npc, {"kind": "place", "name": "Kara Kuzgun Kütüphanesi", "place_kind": "library",
                               "about": "eski kitaplar var"}, 1)
        if entry is None:
            self.fail("the heard place was not recorded")
        session = self.session()
        options = self.with_session(lambda: [c for c in grounded_action.candidates(session)
                                             if c["kind"] in {"place", "reference"}])
        named = self.with_session(lambda: grounded_action.worth_naming(session, "Oraya gidiyorum.", options))
        self.assertIn(entry["place_id"], [o["id"] for o in named], [o["label"] for o in named])

    async def test_misrouted_lines(self):
        for line in ("4 bakırım var mı?", "Teşekkür edip tavernaya gidiyorum.", "Teşekkür edip handan çıkıyorum."):
            # the lore gate (turn.py world_subject_question) is this classifier in "do" mode: it must not own these
            self.assertFalse(local_dialogue.is_world_subject_question(line), line)
        world = self.session().world_state
        self.speaker()
        reply = await self.turn("4 bakırım var mı?")
        self.assertNotIn(LORE, self.narration(reply))
        self.assertIn("Kesende", self.narration(reply))  # D-611: the purse question has its owner in "do" mode
        reply = await self.turn("Teşekkür edip tavernaya gidiyorum.")
        self.assertNotIn(LORE, self.narration(reply))
        self.assertNotEqual(world["location"], CITY)
        inn = world["location"]
        reply = await self.turn("Teşekkür edip handan çıkıyorum.")
        self.assertNotIn(LORE, self.narration(reply))
        self.assertEqual(world["location"], CITY)
        self.assertNotEqual(inn, CITY)

    async def test_generic_alias_only_with_one_match(self):
        world = self.session().world_state
        local_places.create_local_place(world, CITY, "archive", name="Eski Arşiv")
        second = local_places.create_local_place(world, CITY, "archive", name="Yeni Arşiv")
        if second is None:
            self.fail("the second archive was not made")
        second["rumoured"] = True  # what record_mention writes for a place someone only named
        reply = await self.turn("Arşive gidiyorum.")
        text = self.narration(reply)
        self.assertEqual(world["location"], CITY, text)
        self.assertIn("Hangisine gidiyorsun?", text)
        self.assertIn("Eski Arşiv", text)
        self.assertIn("Yeni Arşiv", text)
        reply = await self.turn("Yeni Arşiv'e gidiyorum.")  # its own name still walks
        self.assertEqual(world["location"], second["id"], self.narration(reply))

    def two_archives(self):
        world = self.session().world_state
        first = local_places.create_local_place(world, CITY, "archive", name="Eski Arşiv")
        second = local_places.create_local_place(world, CITY, "archive", name="Yeni Arşiv")
        if first is None or second is None:
            self.fail("the two archives were not made")
        self.assertNotIn("rumoured", second)
        return first, second

    def standing(self):
        """Return what a question must leave alone: place, clock and world purse."""
        world = self.session().world_state
        return copy.deepcopy(
            (world["location"], world.get("campaign_time"), world.get("currency")))

    async def asks_which(self, line, front=None):
        before = self.standing()
        text = self.narration(await self.turn(line, front=front))
        self.assertIn(ASK, text)
        self.assertIn("Eski Arşiv", text)
        self.assertIn("Yeni Arşiv", text)
        self.assertEqual(self.standing(), before, text)

    async def test_generic_word_asks_when_two_real_places_share_the_kind(self):
        """D-610: two real places of one kind: the generic word asks, moves nobody."""
        _first, second = self.two_archives()
        await self.asks_which("Arşive gidiyorum.")
        reply = await self.turn("Yeni Arşiv'e gidiyorum.")  # a full name goes at once
        self.assertEqual(self.session().world_state["location"], second["id"],
                         self.narration(reply))

    async def test_generic_word_asks_with_a_front_reading_of_one_of_them(self):
        """D-610, D-299: the front reading picks one listed archive; still only a question."""
        first, second = self.two_archives()
        await self.asks_which("Arşive gidiyorum.",
                              front={"kind": "go_to", "place_id": first["id"]})
        reply = await self.turn("Yeni Arşiv'e gidiyorum.",
                                front={"kind": "go_to", "place_id": second["id"]})
        self.assertEqual(self.session().world_state["location"], second["id"],
                         self.narration(reply))

    async def test_generic_word_in_a_chained_line_asks_too(self):
        """D-610: a chain must not take the first archive and spend the search."""
        self.two_archives()
        await self.asks_which("Arşive gidip rafa bakıyorum.")

    async def test_generic_word_asks_for_two_real_taverns(self):
        world = self.session().world_state
        self.save_places(("tavern", "Kara Kuzgun Hanı"), ("tavern", "Gümüş Kadeh Hanı"))
        before = self.standing()
        text = self.narration(await self.turn("Hana gidiyorum."))
        self.assertIn(ASK, text)
        self.assertIn("Kara Kuzgun Hanı", text)
        self.assertIn("Gümüş Kadeh Hanı", text)
        self.assertEqual(self.standing(), before, text)
        self.assertEqual(world["location"], CITY)

    async def test_standing_in_one_estate_the_inner_room_is_not_a_question(self):
        """Ruling (D-610): inside one of two, going further in is its inner room."""
        world = self.session().world_state
        first = local_places.create_local_place(world, CITY, "estate", name="Eski Konak")
        second = local_places.create_local_place(world, CITY, "estate", name="Yeni Konak")
        if first is None or second is None:
            self.fail("the two estates were not made")
        await self.turn("Eski Konak'a gidiyorum.")  # the first visit builds the inner room
        self.assertEqual(world["location"], first["id"])
        text = self.narration(await self.turn("Konağın içine giriyorum."))
        self.assertNotIn(ASK, text)
        self.assertIn("kâhya", text)  # the steward at the inner door answers

    async def test_generic_alias_question_is_recorded_like_other_clarifications(self):
        world = self.session().world_state
        local_places.create_local_place(world, CITY, "archive", name="Eski Arşiv")
        heard = local_places.create_local_place(world, CITY, "archive", name="Yeni Arşiv")
        if heard is None:
            self.fail("the second archive was not made")
        heard["rumoured"] = True
        before = len(self.session().messages)
        reply = await self.turn("Arşive gidiyorum.")
        text = self.narration(reply)
        tail = [m.get("content") for m in self.session().messages[before:]]
        self.assertTrue(any("Arşive gidiyorum." in str(c) for c in tail), tail)
        self.assertEqual(sum("Hangisine gidiyorsun?" in str(c) for c in tail), 1, (tail, text))
        self.assertEqual(world["location"], CITY)

    async def test_a_generic_word_walks_when_the_town_holds_one_such_place(self):
        world = self.session().world_state
        only = local_places.create_local_place(world, CITY, "archive", name="Eski Arşiv")
        if only is None:
            self.fail("the archive was not made")
        reply = await self.turn("Arşive gidiyorum.")
        self.assertEqual(world["location"], only["id"], self.narration(reply))

    async def test_heard_inn_name_routes_to_inn(self):
        world = self.session().world_state
        self.hear_inn()
        reply = await self.turn("Hana gidiyorum.")
        text = self.narration(reply)
        self.assertNotIn("giremiyorsun", text)
        self.assertEqual(world["locations"][world["location"]]["name"], "Kara Kuzgun Hanı", text)
        inn = world["location"]
        world["location"] = CITY
        reply = await self.turn("Kara Kuzgun Hanı'na gidiyorum.")
        self.assertNotIn("giremiyorsun", self.narration(reply))
        self.assertEqual(world["location"], inn)

    async def test_heard_inn_name_routes_to_inn_when_the_front_lists_it(self):
        world = self.session().world_state
        self.hear_inn()
        session = self.session()
        ref = self.with_session(lambda: next(c["id"] for c in grounded_action.candidates(session)
                                             if c["kind"] == "reference"))
        reply = await self.turn("Kara Kuzgun Hanı'na gidiyorum.", front={"kind": "go_to", "place_id": ref})
        self.assertNotIn("giremiyorsun", self.narration(reply))
        self.assertEqual(world["locations"][world["location"]]["name"], "Kara Kuzgun Hanı")

    def hear_two_kuzgun_places(self) -> None:
        """Hear the inn, then the library of the same two first words."""
        world = self.session().world_state
        npc = self.hear_inn()
        mention = {"kind": "place", "name": LIBRARY, "place_kind": "library",
                   "about": "eski kitaplar var"}
        library = heard_rumours.record_mention(game, world, npc, mention, 1)
        self.assertIsNotNone(library)

    def save_places(self, *named: tuple[str, str],
                    noun: str | None = None) -> list[dict]:
        """Save places of this town by (kind, name), as a finished visit would."""
        run = grounded_action._Run(self.session(), "x")
        made = [grounded_action._create_venue(run, CITY, name=name, kind=kind,
                                              provenance={}, noun=noun)
                for kind, name in named]
        self.check(None not in made, "a place was not made")
        return [place for place in made if place is not None]

    def person_at(self, where: str | None = None, name: str = KARA) -> None:
        """Add a person called Kara Kuzgun (or `name`), here or at another place."""
        world = self.session().world_state
        world["npcs"].append({
            "id": "npc_kuzgun", "name": name, "public_name": name, "role": "Tüccar",
            "reality_layer": "PROCEDURAL_LOCAL_FICTION", "relationship": "neutral",
            "knowledge": [], "combat_status": "active", "current_hp": 12,
            "status": "active", "memory": [], "location": where or world["location"]})

    def place_name(self) -> str:
        """Name of the place the player is in."""
        world = self.session().world_state
        return world["locations"][world["location"]]["name"]

    def check(self, ok: object, shown: object) -> None:
        """Fail with what was shown when the claim does not hold."""
        if not ok:
            self.fail(shown)

    async def stays_put(self, line: str, *, asks: bool,
                        front: dict | None = None) -> str:
        """Take the line: nothing moves, is spent or paid; the question shows or not."""
        before = self.standing()
        text = self.narration(await self.turn(line, front=front))
        here = self.session().world_state["location"]
        shown = (here, self.standing(), "Hangisine" in text)
        self.check(shown == (CITY, before, asks), text)
        return text

    async def asks_two(self, line: str, *names: str,
                       front: dict | None = None) -> None:
        """Make the line get the which-place question naming all the places."""
        text = await self.stays_put(line, asks=True, front=front)
        self.check(all(name in text for name in names), text)

    async def test_heard_inn_by_short_name_walks(self) -> None:
        """P-K13-1: the name without the kind word goes at once when it fits."""
        self.hear_inn()
        text = self.narration(await self.turn(SHORT))
        self.check("giremiyorsun" not in text and self.place_name() == HEARD, text)

    async def test_heard_inn_short_name_walks_with_the_front_on(self) -> None:
        """P-K13-1: the front lists the heard inn; the short name still walks."""
        self.hear_inn()
        session = self.session()
        ref = self.with_session(lambda: next(
            c["id"] for c in grounded_action.candidates(session)
            if c["kind"] == "reference"))
        reply = await self.turn(SHORT, front={"kind": "go_to", "place_id": ref})
        self.check(self.place_name() == HEARD, self.narration(reply))

    async def test_heard_inn_short_name_in_a_chain_walks(self) -> None:
        """P-K13-1: a chained line names the inn by its short name and reaches it."""
        self.hear_inn()
        text = self.narration(await self.turn("Kara Kuzgun'a gidip oda soruyorum."))
        self.check(HEARD in text and FAILED_WALK not in text, text)
        self.check("giremiyorsun" not in text, text)

    async def test_short_name_of_two_places_asks_and_spends_nothing(self) -> None:
        """P-K13-1: a short name that fits a heard inn and a heard library asks."""
        self.hear_two_kuzgun_places()
        for line in (SHORT, "Kara Kuzgun'a gidip oda soruyorum."):
            await self.asks_two(line, INN, LIBRARY)

    async def test_short_name_of_two_heard_inns_asks(self) -> None:
        """P-K13-1: two heard inns, the same short name: the question, not silence."""
        self.hear_inn()
        self.hear_inn("Kara Kuzgun Meyhanesi")
        await self.asks_two(SHORT, INN, "Kara Kuzgun Meyhanesi")

    async def test_short_name_of_two_saved_places_asks(self) -> None:
        """P-K13-1: two saved places, the same short name: going or entering."""
        self.save_places(("library", LIBRARY), ("archive", ARCHIVE))
        for line in (SHORT, "Kara Kuzgun'a giriyorum."):
            await self.asks_two(line, LIBRARY, ARCHIVE)

    async def test_short_name_of_two_asks_with_a_front_reading(self) -> None:
        """P-K13-1, D-610: the front picks one of the two; still only a question."""
        pair = self.save_places(("library", LIBRARY), ("tavern", INN))
        for place in pair:
            await self.asks_two(SHORT, INN, LIBRARY,
                                front={"kind": "go_to", "place_id": place["id"]})

    async def test_focus_on_one_place_does_not_decide_between_two(self) -> None:
        """P-K13-1: after a visit to the inn, the short name still asks."""
        self.save_places(("tavern", INN), ("library", LIBRARY))
        await self.turn("Kara Kuzgun Han'a gidiyorum.")
        self.check(self.place_name() == INN, self.place_name())
        self.session().world_state["location"] = CITY
        await self.asks_two(SHORT, INN, LIBRARY)

    async def test_short_name_of_a_person_here_is_not_a_place(self) -> None:
        """P-K13-1 pin: a person has the name here; no walk to the inn, no question."""
        self.hear_inn()
        self.person_at()
        await self.stays_put(SHORT, asks=False)

    async def test_a_person_elsewhere_leaves_the_short_name_to_the_inn(self) -> None:
        """K21 Ruling: a person present here takes the short name; one elsewhere not."""
        self.hear_inn()
        self.person_at("fr:city:elsewhere")
        text = self.narration(await self.turn(SHORT))
        self.check("giremiyorsun" not in text and self.place_name() == HEARD, text)

    async def test_a_person_elsewhere_leaves_the_short_name_to_a_saved_place(
            self) -> None:
        """K21 Ruling: Berrin lives elsewhere, so "Berrin Taş" goes to its inn."""
        inn = "Berrin Taş Han"
        self.save_places(("tavern", inn))
        self.person_at("fr:city:elsewhere", name="Berrin")
        text = self.narration(await self.turn("Berrin Taş'a gidiyorum."))
        self.check(self.place_name() == inn, text)

    async def test_a_dead_person_here_leaves_the_short_name_to_a_saved_place(
            self) -> None:
        """K21 Ruling: a dead Berrin lying here is not a person to walk to."""
        inn = "Berrin Taş Han"
        self.save_places(("tavern", inn))
        self.person_at(name="Berrin")
        self.session().world_state["npcs"][-1]["combat_status"] = "dead"
        text = self.narration(await self.turn("Berrin Taş'a gidiyorum."))
        self.check(self.place_name() == inn, text)

    async def test_a_person_here_keeps_the_short_name_from_a_saved_place(
            self) -> None:
        """K21 Ruling pin: the same Berrin standing here: no walk, no question."""
        self.save_places(("tavern", "Berrin Taş Han"))
        self.person_at(name="Berrin")
        await self.stays_put("Berrin Taş'a gidiyorum.", asks=False)

    def at_a_door(self, kind: str, names: tuple[str, str], at: int) -> dict:
        """Save two places of the kind and stand at the door of the one at `at`."""
        noun = "dukkan" if kind == "shop" else None  # a shop: a generic building
        places = self.save_places((kind, names[0]), (kind, names[1]), noun=noun)
        grounded_action.note_near(
            self.session().world_state, f"venue-door:{places[at]['id']}")
        return {"here": places[at], "other": places[1 - at]}

    async def goes_in_at_the_door(self, line: str, *, kind: str = "tavern",
                                  names: tuple[str, str] = INNS, at: int = 0,
                                  front_pick: str | None = None) -> None:
        """Make the kind word at a door go into that place with no question."""
        places = self.at_a_door(kind, names, at)
        front = None
        if front_pick:
            front = {"kind": "go_to", "place_id": places[front_pick]["id"]}
        text = self.narration(await self.turn(line, front=front))
        shown = (ASK in text, self.session().world_state["location"])
        self.check(shown == (False, places["here"]["id"]),
                   (line, front_pick, shown, text))

    async def test_at_one_door_the_generic_word_means_that_inn(self) -> None:
        """K21: at either inn's door, the kind word means that inn; no question."""
        for at in (0, 1):
            for line in ("Hana giriyorum.", "Hana gidiyorum."):
                await self.goes_in_at_the_door(line, at=at)
                await self.reset_door_places()

    async def reset_door_places(self, names: tuple[str, str] = INNS) -> None:
        """Make the next door test start from a town without the saved pair."""
        world = self.session().world_state
        for key in [k for k, rec in world["locations"].items() if isinstance(rec, dict)
                    and rec.get("name") in names]:
            world["locations"].pop(key)
        world["location"] = CITY
        grounded_action.note_near(world, None)

    async def test_at_one_door_the_front_may_list_the_other_inn(self) -> None:
        """K21: the reading lists the other inn; the word here still means this one."""
        for at in (0, 1):
            for line in ("Hana giriyorum.", "Hana gidiyorum."):
                await self.goes_in_at_the_door(line, at=at, front_pick="other")
                await self.reset_door_places()

    async def test_at_one_door_the_front_may_list_this_inn(self) -> None:
        """K21: the reading lists this inn; still that inn, no question."""
        for at in (0, 1):
            for line in ("Hana giriyorum.", "Hana gidiyorum."):
                await self.goes_in_at_the_door(line, at=at, front_pick="here")
                await self.reset_door_places()

    async def test_at_a_door_other_kinds_mean_that_place(self) -> None:
        """K21: archives and shops: the second one's door is the place meant."""
        for kind, names, line in (
                ("archive", ("Eski Arşiv", "Yeni Arşiv"), "Arşive giriyorum."),
                ("archive", ("Eski Arşiv", "Yeni Arşiv"), "Arşive gidiyorum."),
                ("shop", ("Pas Tezgah", "Gümüş Tezgah"), "Dükkana giriyorum.")):
            for pick in (None, "other"):
                await self.goes_in_at_the_door(line, kind=kind, names=names, at=1,
                                               front_pick=pick)
                await self.reset_door_places(names)

    async def test_at_a_door_a_chained_line_means_that_inn(self) -> None:
        """K21: "hana girip oda soruyorum" at the second inn's door: no question."""
        places = self.at_a_door("tavern", INNS, 1)
        text = self.narration(await self.turn("Hana girip oda soruyorum."))
        self.check("Hangisine" not in text, text)
        self.check(self.session().world_state["location"] == places["here"]["id"], text)

    async def test_short_name_of_a_person_and_two_places_no_question(self) -> None:
        """P-K13-1 pin: a person is here and two places fit the name: no question."""
        self.save_places(("library", LIBRARY), ("archive", ARCHIVE))
        self.person_at()
        await self.stays_put(SHORT, asks=False)

    async def test_one_common_word_does_not_start_matching_a_place(self) -> None:
        """P-K13-1 pin: one word of the name is not enough; nothing moves."""
        self.hear_inn()
        await self.stays_put("Kara'ya gidiyorum.", asks=False)

    def the_place_meant(self, line: str) -> tuple:
        """Return what the flag-off place path decides, spending nothing."""
        session, before = self.session(), self.standing()
        world = session.world_state
        settlement = local_places.settlement_of(world, world["location"])
        kind = local_places.is_local_place_visit(line)
        decide = operator.attrgetter("_the_place_meant")(game)  # the engine's own name
        answer = decide(session, world, settlement, kind, None, line)
        self.check(self.standing() == before, (line, "the path spent something"))
        return answer

    def check_meant(self, line: str, here: dict) -> None:
        """Fail unless the place path means `here` and asks nothing."""
        meant, asked = self.the_place_meant(line)
        self.check(asked is None and meant and meant["id"] == here["id"],
                   (line, meant, asked))

    async def test_the_place_path_at_a_door_means_that_inn(self) -> None:
        """D-677: the flag-off place path at either inn's door: that inn, no ask."""
        for at in (0, 1):
            for line in ("Hana giriyorum.", "Hana gidiyorum."):
                self.check_meant(line, self.at_a_door("tavern", INNS, at)["here"])
                await self.reset_door_places()

    async def test_the_place_path_at_a_door_of_other_kinds(self) -> None:
        """D-677: archives and shops: the place path means the door's place."""
        for kind, names, line in (
                ("archive", ("Eski Arşiv", "Yeni Arşiv"), "Arşive gidiyorum."),
                ("shop", ("Pas Tezgah", "Gümüş Tezgah"), "Dükkana giriyorum.")):
            self.check_meant(line, self.at_a_door(kind, names, 1)["here"])
            await self.reset_door_places(names)

    async def test_the_place_path_away_from_the_doors_still_asks(self) -> None:
        """D-677 pin: two inns and no door near: the question stays."""
        self.save_places(("tavern", INNS[0]), ("tavern", INNS[1]))
        meant, asked = self.the_place_meant("Hana giriyorum.")
        self.check(meant is None and asked and ASK in asked["narration"],
                   (meant, asked))

    def check_deciding_writes_nothing(self, line: str, inn: str | None = None) -> None:
        """Fail if only deciding the line replaces or adds a saved record."""
        session = self.session()
        world = session.world_state
        world.pop(grounded_action.KEY, None)
        before = dict(world)
        listed = {"id": inn, "inside": False} if inn else None
        self.with_session(lambda: grounded_action.resolve_turn(
            session, line, allow_model=False, dry_run=True, listed_place=listed))
        changed = [key for key in {*before, *world}
                   if before.get(key) is not world.get(key)]
        with self.subTest(line=line, inn=inn):
            self.check(not changed, changed)

    async def test_deciding_a_bare_walk_keeps_the_saved_records(self) -> None:
        """K25: reading the near door must not make `grounded_actions`.

        A made key is undone by putting a deep copy of the world back, and every
        record the turn already holds (an event, a person) is then a stale copy.
        """
        for line in ("Geri dönüyorum.", "Kale'ye gidiyorum."):
            self.check_deciding_writes_nothing(line)
        one = self.save_places(("tavern", INNS[0]))[0]["id"]
        self.check_deciding_writes_nothing("Hana gidiyorum.", one)
        self.save_places(("tavern", INNS[1]))
        self.check_deciding_writes_nothing("Hana gidiyorum.")
        self.check_deciding_writes_nothing("Hana gidiyorum.", one)
        self.check_deciding_writes_nothing("Oraya gidiyorum.", one)
