"""K23 (D-530 growth fix): pins for the helpers split further to bring their radon rank back to B.

Characterization: each function answers what it answered before it was split. Owners that touch a session, a model or
the lore store are replaced by recorders, so a test shows which owner took the line and with what. No campaign.
"""
from __future__ import annotations

import re
import unittest
from typing import Any
from unittest.mock import patch

import game
import npc_speech_boundary

FALL = game._TURN_FALL_THROUGH
CODE = "INVENTED_PLAYER_ACTION"
LATE_PRESENT = "CANONICAL_NPC_LOCATION_CONTRADICTION"
AMBIGUOUS = "AMBIGUOUS_NPC_IDENTITY"
TRAVEL = ("ulas", "var", "gir", "git", "yuru", "gec", "ilerle", "don", "yaklas")


def rejected(code: str, span: str | None = None) -> dict[str, Any]:
    return {"reject": code, "span": span}


def invented(text: str, *, stems: tuple[str, ...] = (), name_question: bool = False, observe: bool = False,
             spoken: int | None = None, travel: bool = False) -> Any:
    return game._nsd_reject_invented_player_act(
        agency_prefixes=game._nsd_agency_prefixes_cek(), input_verb_stems=set(stems),
        npc_name_question=name_question, observe_result=observe, player_action_text=text, reject=rejected,
        second_person_verb=game._nsd_second_person_verb(), spoken_start=spoken, text=text,
        travel_prefixes=TRAVEL, travel_result=travel)


class TestInventedPlayerActKeepsItsRules(unittest.TestCase):
    def test_a_clear_action_the_player_never_took_is_rejected_with_its_words(self) -> None:
        self.assertEqual(invented("Kılıcını çektin."), rejected(CODE, "çektin"))
        self.assertEqual(invented("Eve geldin."), rejected(CODE, "geldin"))

    def test_a_verb_the_player_typed_is_not_invented(self) -> None:
        self.assertIs(invented("Kılıcını çektin.", stems=("cek",)), FALL)

    def test_the_welcome_and_the_asked_name_and_the_modal_are_not_claims(self) -> None:
        self.assertIs(invented("Hoş geldin."), FALL)
        self.assertIs(invented("Adını dedin.", name_question=True), FALL)
        self.assertEqual(invented("Adını dedin."), rejected(CODE, "dedin"))
        self.assertIs(invented("Gidebilirsin."), FALL)

    def test_a_sensed_thing_is_no_claim_only_when_the_result_observed_it(self) -> None:
        self.assertIs(invented("kabul ettiğini duydun.", observe=True), FALL)
        self.assertEqual(invented("kabul ettiğini duydun."), rejected(CODE, "duydun"))

    def test_getting_lost_in_sounds_is_a_figure_of_speech(self) -> None:
        self.assertIs(invented("seslerin arasında kayboldun."), FALL)
        self.assertEqual(invented("Kalabalığın arasında kayboldun."), rejected(CODE, "kayboldun"))

    def test_an_unverified_consent_is_left_to_its_own_rule(self) -> None:
        self.assertIs(invented("Teklifi kabul ettin."), FALL)
        self.assertEqual(invented("Teklifi karar ettin."), rejected(CODE, "ettin"))

    def test_what_an_npc_says_the_player_may_do_is_not_what_the_player_did(self) -> None:
        said = 'Satıcı: "Bir tane alırsın."'
        self.assertIs(invented(said, spoken=said.index('"')), FALL)
        self.assertEqual(invented(said), rejected(CODE, "alırsın"))
        walked = 'Satıcı: "İçeri girersin."'
        self.assertEqual(invented(walked, spoken=walked.index('"')), rejected(CODE, "girersin"))

    def test_a_walk_the_result_completed_is_not_invented(self) -> None:
        self.assertIs(invented("Köprüye gittin.", travel=True), FALL)
        self.assertEqual(invented("Köprüye gittin."), rejected(CODE, "gittin"))
        self.assertIs(invented("Bir adım atladın.", travel=True), FALL)
        self.assertEqual(invented("Kuyuya atladın.", travel=True), rejected(CODE, "atladın"))


def world(npcs: list[dict[str, Any]]) -> dict[str, Any]:
    return {"npcs": npcs, "location": "forest", "locations": {"forest": {}}}


def elsewhere(which: str, text: str, npcs: list[dict[str, Any]], target: dict[str, Any] | None = None) -> Any:
    function = getattr(game, f"_nsd_npc_elsewhere_{which}")
    return function(current_location="forest", npc_target=target, reject=rejected, text=text,
                    world_state=world(npcs))


MIRA_INN = {"id": "a", "name": "Mira", "location": "inn"}
MIRA_FOREST = {"id": "b", "name": "Mira", "location": "forest"}


class TestNpcElsewhereKeepsItsWords(unittest.TestCase):
    def test_a_person_from_another_place_who_speaks_here_is_rejected(self) -> None:
        for which in ("late", "early"):
            with self.subTest(which=which):
                self.assertEqual(elsewhere(which, "Mira dedi ki: tamam, der.", [MIRA_INN]),
                                 rejected(LATE_PRESENT, "Mira"))

    def test_a_mention_without_presence_or_a_person_who_is_here_is_fine(self) -> None:
        for which in ("late", "early"):
            with self.subTest(which=which):
                self.assertIs(elsewhere(which, "Orman sessiz.", [MIRA_INN]), FALL)
                self.assertIs(elsewhere(which, "Mira durur.", [MIRA_FOREST]), FALL)
                self.assertIs(elsewhere(which, "Mira gelir ama hiçbir şey demez.", [MIRA_INN]), FALL)

    def test_the_accent_forms_of_the_two_scans_stay_different(self) -> None:
        self.assertEqual(elsewhere("early", "Mira yanına yaklaştı.", [MIRA_INN]), rejected(LATE_PRESENT, "Mira"))
        self.assertIs(elsewhere("late", "Mira yanına yaklaştı.", [MIRA_INN]), FALL)

    def test_two_people_with_one_name_need_the_target_to_tell_them_apart(self) -> None:
        both = [MIRA_INN, MIRA_FOREST]
        for which in ("late", "early"):
            with self.subTest(which=which):
                self.assertEqual(elsewhere(which, "Mira der.", both), rejected(AMBIGUOUS, "Mira"))
                self.assertEqual(elsewhere(which, "Mira der.", both, {"id": "z"}), rejected(AMBIGUOUS, "Mira"))
                self.assertIs(elsewhere(which, "Mira der.", both, {"id": "b"}), FALL)
                self.assertEqual(elsewhere(which, "Mira der.", both, {"id": "a"}), rejected(LATE_PRESENT, "Mira"))


def named(text: str, name: str = "Kerem") -> list[re.Match[str]]:
    return list(re.finditer(re.escape(name), text))


class TestPlayerNameInTextKeepsItsRules(unittest.TestCase):
    def check(self, text: str, action: dict[str, Any], *, spoken: int | None = None, name: str = "Kerem") -> Any:
        return game._nsd_check_player_name_in_text(
            action_result=action, character_name_matches=named(text, name), reject=rejected,
            spoken_start=spoken, text=text, world_state=world([]))

    def test_no_name_in_the_text_falls_through(self) -> None:
        self.assertIs(self.check("Orman sessiz.", {}), FALL)

    def test_the_name_is_rejected_unless_a_completed_walk_names_the_arrival(self) -> None:
        self.assertEqual(self.check("Kerem yürür.", {}), rejected("PLAYER_NAME_IN_NARRATION", "Kerem"))
        travel = {"action": "travel", "status": "completed", "success": True}
        self.assertEqual(self.check("Kerem yürür. Kerem de gelir.", travel),
                         rejected("PLAYER_NAME_IN_NARRATION", "Kerem"))
        self.assertEqual(self.check("Kerem yürür.", travel), rejected("PLAYER_NAME_IN_NARRATION", "Kerem"))
        self.assertEqual(self.check("Kerem yürür.", {"action": "travel", "status": "failed", "success": False}),
                         rejected("PLAYER_NAME_IN_NARRATION", "Kerem"))

    def test_a_name_said_only_before_the_speech_is_a_stage_direction(self) -> None:
        text = 'Kerem bakar. Mira: "Merhaba."'
        result = self.check(text, {}, spoken=text.index('"'))
        self.assertEqual(result, {"reject": "PLAYER_NAME_IN_NARRATION", "span": "Kerem", "source_field": "stage_direction"})
        self.assertEqual(self.check(text, {}, spoken=0), rejected("PLAYER_NAME_IN_NARRATION", "Kerem"))

    def test_an_arrival_clause_with_the_place_is_allowed(self) -> None:
        travel = {"action": "travel", "status": "completed", "success": True}
        with patch.object(game, "_location_alias_values", return_value=["orman"]):
            self.assertIs(self.check("Kerem orman ulaştı.", travel), game._TURN_FALL_THROUGH)
            self.assertEqual(self.check("Kerem kuyuya ulaştı.", travel),
                             rejected("PLAYER_NAME_IN_NARRATION", "Kerem"))


def entity(scan: str, *, narration: str | None = None, registered: set[str] | None = None,
           places: set[str] | None = None, forms: set[str] | None = None, action: dict[str, Any] | None = None) -> Any:
    return game._nsd_reject_unregistered_entity(
        action_result=action or {}, entity_narration=narration or scan, entity_scan=scan,
        known_place_forms=forms or set(), known_places=places or set(),
        name_patterns=[r"\b([A-ZÇĞİÖŞÜ][a-zçğıöşü]+)\b"], registered_name_tokens=set(),
        registered_names=registered or set(), reject_entity=lambda name: {"entity": name},
        world_state={"npcs": [{"id": "n", "name": "Mira"}], "location": "forest"})


class TestUnregisteredEntityKeepsItsRules(unittest.TestCase):
    def test_an_unknown_name_is_rejected_with_its_words(self) -> None:
        self.assertEqual(entity("Bolgar geldi."), {"entity": "Bolgar"})

    def test_a_registered_name_a_known_place_and_a_place_form_pass(self) -> None:
        self.assertIs(entity("Bolgar geldi.", registered={"bolgar"}), FALL)
        self.assertIs(entity("Bolgar geldi.", places={"bolgar"}), FALL)
        self.assertIs(entity("Bolgar geldi.", forms={"bolgar"}), FALL)

    def test_a_sentence_opener_and_a_bir_after_a_quote_pass(self) -> None:
        self.assertIs(entity("Sonra geldi."), FALL)
        self.assertIs(entity('"Bir adam geldi'), FALL)

    def test_the_first_unknown_name_of_several_decides(self) -> None:
        self.assertEqual(entity("Mira ve Bolgar ve Tomas"), {"entity": "Mira"})
        self.assertEqual(entity("Mira ve Bolgar ve Tomas", registered={"mira"}), {"entity": "Bolgar"})

    def test_a_scene_object_is_not_an_invented_person(self) -> None:
        self.assertIs(entity("Masa vardı."), FALL)

    def test_a_transfer_the_result_backs_passes(self) -> None:
        with patch.object(game, "_authorized_item_transfer_matches", return_value=True) as backed:
            self.assertIs(entity("Bolgar geldi."), FALL)
        backed.assert_called_once_with("Bolgar", {})


def hidden(narration: str, npcs: list[Any], target: dict[str, Any] | None = None,
           speech: Any = None) -> Any:
    return game._nsd_reject_hidden_npc_identity(
        action_result={}, attributed_speech=speech, narration=narration,
        npc_speech_boundary=npc_speech_boundary, npc_target=target, reject=rejected, world_state=world(npcs))


class TestHiddenNpcIdentityKeepsItsRules(unittest.TestCase):
    def test_a_name_or_role_the_player_has_not_learned_is_rejected(self) -> None:
        stranger = {"id": "n", "name": "Bolgar", "role": "demirci", "name_known_to_player": False}
        self.assertEqual(hidden("Bolgar geldi.", [stranger]), rejected("HIDDEN_NPC_IDENTITY_DISCLOSURE", "Bolgar"))
        role_hidden = {"id": "n", "name": "Bolgar", "role": "demirci", "role_known_to_player": False}
        self.assertEqual(hidden("Demirci geldi.", [role_hidden]), rejected("HIDDEN_NPC_IDENTITY_DISCLOSURE", "demirci"))

    def test_a_known_person_a_missing_mention_and_a_non_dict_entry_pass(self) -> None:
        self.assertIs(hidden("Bolgar geldi.", [{"id": "n", "name": "Bolgar"}]), FALL)
        self.assertIs(hidden("Orman sessiz.", [{"id": "n", "name": "Bolgar", "name_known_to_player": False}]), FALL)
        self.assertIs(hidden("Bolgar geldi.", ["Bolgar"]), FALL)

    def test_the_first_hidden_person_decides_and_the_name_is_tried_before_the_role(self) -> None:
        both = {"id": "n", "name": "Bolgar", "role": "demirci", "name_known_to_player": False,
                "role_known_to_player": False}
        self.assertEqual(hidden("Bolgar demirci.", [both]), rejected("HIDDEN_NPC_IDENTITY_DISCLOSURE", "Bolgar"))

    def test_a_stranger_who_names_himself_in_his_own_speech_is_still_rejected(self) -> None:
        stranger = {"id": "n", "name": "Bolgar", "name_known_to_player": False}
        self.assertEqual(hidden('Bolgar: "Ben Bolgar."', [stranger]), rejected("HIDDEN_NPC_IDENTITY_DISCLOSURE", "Bolgar"))
        result = hidden('Mira: "Ben Bolgar."', [stranger], target=stranger)
        self.assertEqual(result, rejected("HIDDEN_NPC_IDENTITY_DISCLOSURE", "Bolgar"))

    def test_a_month_word_is_masked_from_the_scan_but_a_bare_name_is_not(self) -> None:
        kasim = {"id": "n", "name": "Kasım", "name_known_to_player": False}
        self.assertIs(hidden("Kasım ayında kar yağar.", [kasim]), FALL)
        self.assertEqual(hidden("Kasım gülümsüyor.", [kasim]), rejected("HIDDEN_NPC_IDENTITY_DISCLOSURE", "Kasım"))

    def test_a_known_two_word_place_label_is_masked_from_the_scan(self) -> None:
        namesake = {"id": "n", "name": "Kuzey", "name_known_to_player": False}
        place = world([namesake])
        place["locations"]["gate"] = {"name": "Kuzey Kapı"}

        def call(text: str) -> Any:
            return game._nsd_reject_hidden_npc_identity(
                action_result={}, attributed_speech=None, narration=text,
                npc_speech_boundary=npc_speech_boundary, npc_target=None, reject=rejected, world_state=place)
        self.assertIs(call("Kuzey Kapı açıldı."), FALL)
        self.assertEqual(call("Kuzey geldi."), rejected("HIDDEN_NPC_IDENTITY_DISCLOSURE", "Kuzey"))

    def test_the_public_speaker_may_say_his_own_name_before_a_namesake_stranger(self) -> None:
        speaker = {"id": "t", "name": "Bolgar", "location": "forest"}
        namesake = {"id": "o", "name": "Bolgar", "name_known_to_player": False}
        speech = {"source": "experimental_attributed_speech", "speaker_id": "t", "spoken_text": "Ben Bolgar.",
                  "stage_direction": "Mira bakar."}
        said = {"npc_id": "t", "status": "experimental_attributed_speech", "action": "dialogue"}

        def call(payload: Any) -> Any:
            return game._nsd_reject_hidden_npc_identity(
                action_result=said, attributed_speech=payload, narration="Mira bakar. Ben Bolgar.",
                npc_speech_boundary=npc_speech_boundary, npc_target=speaker, reject=rejected,
                world_state=world([speaker, namesake]))
        self.assertIs(call(speech), FALL)
        self.assertEqual(call(None), rejected("HIDDEN_NPC_IDENTITY_DISCLOSURE", "Bolgar"))


class Recorder:
    def __init__(self) -> None:
        self.calls: list[tuple[str, tuple[Any, ...], dict[str, Any]]] = []

    def owner(self, name: str, value: Any = None) -> Any:
        def call(*args: Any, **kwargs: Any) -> Any:
            self.calls.append((name, args, kwargs))
            return value
        return call


class TestUnverifiedDialogueClaimKeepsItsBranches(unittest.TestCase):
    def claim(self, **kwargs: Any) -> tuple[Any, list[str]]:
        recorder = Recorder()
        settings: dict[str, Any] = {
            "claimed_npc": None, "experimental_unverified_claim": None, "interaction_mode": "say",
            "npc_target": None, "player_input": "dedim", "spoken_reference": False, "supported_entry": None,
            "told_support": False, "world_state": {"location": "forest"}}
        settings.update(kwargs)

        def finish(*args: Any, **more: Any) -> Any:
            recorder.calls.append(("finish", args, more))
            return ("finished", args[1], more)

        with (patch.object(game, "record_npc_interaction", recorder.owner("record")),
              patch.object(game, "_rpt_action_result_action", recorder.owner("supported_result", {"r": 1})),
              patch.object(game, "_rpt_claimed_npc_response", recorder.owner("response", "cevap")),
              patch.object(game, "_rpt_unverified_dialogue_result", recorder.owner("unsupported_result", {"r": 2}))):
            result = game._rpt_unverified_dialogue_claim(finish_turn=finish, **settings)
        return result, [name for name, _args, _kw in recorder.calls]

    def test_told_support_clears_the_claim_and_a_spoken_reference_keeps_it(self) -> None:
        self.assertEqual(self.claim(told_support=True, experimental_unverified_claim=True), ((False,), []))
        self.assertEqual(self.claim(spoken_reference=True, experimental_unverified_claim=True), ((True,), []))
        self.assertEqual(self.claim(spoken_reference=True, experimental_unverified_claim=None), ((None,), []))

    def test_the_addressed_person_in_the_scene_answers_in_character(self) -> None:
        npc = {"id": "n", "location": "forest", "name": "Mira"}
        self.assertEqual(self.claim(claimed_npc=npc, npc_target={"id": "n"}), ((True,), []))
        recorded = ["response", "unsupported_result", "record", "finish"]
        for change, expected in (({"interaction_mode": "ask_dm"}, recorded), ({"npc_target": {"id": "x"}}, recorded),
                                 ({"npc_target": None}, recorded),
                                 ({"world_state": {"location": "inn"}}, ["response", "unsupported_result", "finish"])):
            with self.subTest(change=change):
                settings: dict[str, Any] = {"claimed_npc": npc, "npc_target": {"id": "n"}, **change}
                result, calls = self.claim(**settings)
                self.assertEqual(calls, expected)
                self.assertEqual(result[0], "finished")

    def test_a_supported_entry_answers_from_memory_with_the_quote_when_there_is_one(self) -> None:
        npc = {"id": "n", "location": "forest", "name": "Mira"}
        result, calls = self.claim(claimed_npc=npc, supported_entry='O dedi: "Gel."')
        self.assertEqual(calls, ["supported_result", "record", "finish"])
        self.assertEqual(result[1], 'Mira, "Evet, bunu söylemiştim: Gel." diye yanıt verir.')
        self.assertEqual(result[2], {"safety_reason_code": "NPC_MEMORY_SUPPORTED_CLAIM",
                                     "safety_handling": "python_memory_response"})
        result, _calls = self.claim(claimed_npc=npc, supported_entry="O konuşmuştu.")
        self.assertEqual(result[1], 'Mira, "Evet, bunu daha önce konuştuğumuzu hatırlıyorum," diye yanıt verir.')

    def test_without_support_the_answer_is_recorded_only_for_a_person_in_the_scene(self) -> None:
        here = {"id": "n", "location": "forest", "name": "Mira"}
        away = {"id": "m", "location": "inn", "name": "Tomas"}
        result, calls = self.claim(claimed_npc=here, npc_target={"id": "x"})
        self.assertEqual(calls, ["response", "unsupported_result", "record", "finish"])
        self.assertEqual(result[2], {"safety_reason_code": "NPC_MEMORY_UNSUPPORTED_CLAIM",
                                     "safety_handling": "python_memory_response"})
        self.assertEqual(self.claim(claimed_npc=away)[1], ["response", "unsupported_result", "finish"])
        self.assertEqual(self.claim(claimed_npc=None)[1], ["response", "unsupported_result", "finish"])


class TestNameGivenKeepsItsOrder(unittest.TestCase):
    def given(self, *, disclosed: Any = "Kerem", target: Any = None, active: bool = False,
              compound: bool = False, known: Any = None, allowed: bool = False, query: str = "x",
              exit_value: Any = FALL) -> tuple[Any, list[str], list[Any]]:
        recorder = Recorder()
        npc = {"id": "n"} if target is None else target
        with (patch.object(game, "_rpt_compound_speech_talk", recorder.owner("talk", compound)),
              patch.object(game, "_known_player_name", recorder.owner("known", known)),
              patch.object(game, "_session", return_value=game.GameSession(seed=3)),
              patch("talk_front.old_owner_allowed", recorder.owner("allowed", allowed)),
              patch("talk_front.current", recorder.owner("current", None)),
              patch("local_dialogue.remember_explicit_player_name", recorder.owner("remember")),
              patch.object(game, "_detect_query_type", recorder.owner("detect", query)),
              patch.object(game, "_handle_query", recorder.owner("handle")),
              patch.object(game, "_rpt_compound_speech_npc", recorder.owner("speech_npc", exit_value))):
            result = game._rpt_name_given(
                combat={"active": active}, disclosed_name=disclosed, finish_turn=None, intro_fallback_name="alt",
                npc_target=npc, player_input="line", world_state={})
        names = [name for name, _args, _kw in recorder.calls if name != "current"]
        return result, names, [kw for name, _a, kw in recorder.calls if name == "speech_npc"]

    def test_no_name_a_non_dict_target_a_target_without_id_or_combat_keep_the_fallback(self) -> None:
        cases: list[dict[str, Any]] = [{"disclosed": None}, {"disclosed": ""}, {"target": "n"}, {"target": {"id": 3}},
                                       {"target": {}}, {"active": True}, {"disclosed": "123"}]
        for settings in cases:
            with self.subTest(settings=settings):
                result, names, _speech = self.given(**settings)
                self.assertEqual((result, names), (("alt",), []))

    def test_the_name_is_cleaned_before_it_is_used(self) -> None:
        _result, _names, speech = self.given(disclosed="Ke 1rem!'")
        self.assertEqual([kw["safe_name"] for kw in speech], ["Kerem"])

    def test_a_compound_line_keeps_the_name_in_the_fallback_and_remembers_it(self) -> None:
        result, names, _speech = self.given(compound=True, known="Baska")
        self.assertEqual(result, ("Kerem",))
        self.assertEqual(names, ["talk", "known", "allowed", "remember", "detect", "speech_npc"])

    def test_a_known_name_or_an_allowed_owner_leaves_the_fallback_alone(self) -> None:
        self.assertEqual(self.given(compound=True, known="Kerem")[0], ("alt",))
        self.assertEqual(self.given(compound=True, known="Baska", allowed=True)[0], ("alt",))

    def test_a_simple_line_only_goes_to_the_introduction_owner(self) -> None:
        result, names, _speech = self.given(compound=False)
        self.assertEqual((result, names), (("alt",), ["talk", "speech_npc"]))

    def test_the_identity_question_is_answered_for_a_compound_line_only(self) -> None:
        names = self.given(compound=True, known="Kerem", query="npc_identity")[1]
        self.assertEqual(names, ["talk", "known", "remember", "detect", "handle", "speech_npc"])
        self.assertNotIn("handle", self.given(compound=False, query="npc_identity")[1])

    def test_an_answer_from_the_introduction_owner_ends_the_turn(self) -> None:
        self.assertEqual(self.given(exit_value="done")[0], "done")


def front_gate_session() -> Any:
    session = game.GameSession(seed=3)
    session.world_state["combat"] = {"active": False}
    return session


class TestFrontGateUnlessDoneKeepsItsAnswers(unittest.TestCase):
    def run_gate(self, gate: Any, *, front: Any = None, combat_action: Any = None, done: bool = False,
                 strike: Any = None) -> tuple[Any, list[Any], Any]:
        session = front_gate_session()
        session._thread_gate_done = done
        vars(session)["_front_strike"] = strike
        calls: list[Any] = []

        def dispatch(*args: Any) -> dict[str, Any]:
            calls.append(("dispatch", args[2], args[7], session._thread_gate_done))
            return {"narration": "adım"}

        with (patch.object(game, "_session", return_value=session),
              patch.object(game, "_dpt_front_gate", return_value=gate),
              patch.object(game, "_dispatch_player_turn", dispatch),
              patch("front_proposal.note", lambda *args: calls.append(("note", args[1])))):
            result = game._dpt_front_gate_unless_done(
                action_id=None, check_evidence=None, check_feature=None, combat_action=combat_action, front=front,
                gate="before", interaction_mode="do", messages=[], player_input="line", scene_plan=None,
                session_id="s", target_id="t")
        return result, calls, (session._thread_gate_done, getattr(session, "_thread_turn", "unset"))

    def test_a_reply_is_the_answer(self) -> None:
        self.assertEqual(self.run_gate({"reply": "r"})[0], "r")

    def test_the_paid_line_is_said_by_the_person_and_appended(self) -> None:
        result, calls, state = self.run_gate({"paid_line": "Para verdi.", "npc_id": "n"})
        self.assertEqual(result, {"narration": "adım Para verdi."})
        self.assertEqual(calls, [("dispatch", "n", "say", True)])
        self.assertEqual(state[0], False)

    def test_a_moving_line_goes_on_as_the_walk_it_also_was(self) -> None:
        result, calls, state = self.run_gate({"moving": "Yola çıkarsın.", "npc_id": "n"})
        self.assertEqual(result, {"narration": "Yola çıkarsın. adım"})
        self.assertEqual(calls, [("dispatch", "t", "do", True)])
        self.assertEqual(state, (False, None))

    def test_any_other_gate_turns_the_line_into_speech_to_that_person(self) -> None:
        result, calls, _state = self.run_gate({"npc_id": "n"})
        self.assertEqual((result, calls), (({"npc_id": "n"}, "say", "n"), []))
        self.assertIsInstance(result, game._TurnOutputs)

    def test_no_gate_keeps_the_mode_and_target(self) -> None:
        self.assertEqual(self.run_gate(None)[0], (None, "do", "t"))

    def test_the_recovered_offer_is_noted_unless_the_gate_accepted_it(self) -> None:
        recovered = {"kind": "offer_answer", "recovered_from": "r1"}
        self.assertEqual(self.run_gate(None, front=recovered)[1], [("note", "r1")])
        self.assertEqual(self.run_gate({"decision": "accepted", "npc_id": "n"}, front=recovered)[1], [])
        self.assertEqual(self.run_gate({"decision": "no", "npc_id": "n"}, front=recovered)[1], [("note", "r1")])
        self.assertEqual(self.run_gate(None, front={"kind": "work", "recovered_from": "r1"})[1], [])

    def test_a_combat_action_a_finished_gate_or_a_blow_behind_skip_the_gate(self) -> None:
        cases: list[dict[str, Any]] = [{"combat_action": {"x": 1}}, {"done": True}, {"strike": {"y": 1}}]
        for settings in cases:
            with self.subTest(settings=settings):
                result, calls, _state = self.run_gate({"reply": "r"}, **settings)
                self.assertEqual((result, calls), (("before", "do", "t"), []))


if __name__ == "__main__":
    unittest.main()
