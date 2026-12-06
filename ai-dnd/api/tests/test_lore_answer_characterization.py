"""G4.2 batch C: pin the exact answers of game_parts/lore._supported_lore_question_response before it is split.

Loaded facts only; no campaign, no model, no random. The questions cover every answer step (status, route, focused,
distinct, lord, continues, political form, rebuilding, overview) in English and Turkish, with and without fact notes.
"""
from __future__ import annotations

import json
import unittest

import game

EXPECTED = json.loads(r'''
{
 "FalseFalse|": null,
 "FalseFalse|   ": null,
 "FalseFalse|Bu şehri kim yönetiyor?": null,
 "FalseFalse|Describe the High Road.": "High Road is one of the North’s major trade routes. High Road's status is renewed. High Road is again safe to travel. High Road continues as Trade Way.",
 "FalseFalse|Does Dagult Neverember rule Neverwinter?": "Dagult Neverember is the current Lord of Neverwinter.",
 "FalseFalse|Does King Vharion rule Neverwinter?": null,
 "FalseFalse|Does Waterdeep continue as Neverwinter?": null,
 "FalseFalse|Does the High Road continue as the Trade Way?": "High Road continues as Trade Way.",
 "FalseFalse|Hello there": null,
 "FalseFalse|High Road is safe again?": null,
 "FalseFalse|High Road, Trade Way olarak mı devam ediyor?": "High Road, Trade Way olarak devam eder.",
 "FalseFalse|How far is the High Road from the Trade Way?": null,
 "FalseFalse|How many miles is Neverwinter?": null,
 "FalseFalse|Is Neverwinter a member of the Lords' Alliance?": "Neverwinter is a member of the Lords' Alliance.",
 "FalseFalse|Is Neverwinter in 1501 rebuilding?": "As of 1501 DR, Neverwinter is rebuilding.",
 "FalseFalse|Is Neverwinter part of the Lords' Alliance, and what is its goal?": "Neverwinter is a member of the Lords' Alliance. The stated purpose of the Lords' Alliance includes settlement safety and prosperity.",
 "FalseFalse|Is Neverwinter rebuilding?": "Neverwinter is rebuilding.",
 "FalseFalse|Is Neverwinter safe?": null,
 "FalseFalse|Is The North the same as the Sword Coast?": "The North is distinct from the Sword Coast in the book’s regional grouping.",
 "FalseFalse|Is the High Road safe now?": null,
 "FalseFalse|Is the Lords' Alliance a realm?": "The Lords' Alliance is a settlement coalition, not a realm.",
 "FalseFalse|Lords' Alliance amacı nedir?": "Lords' Alliance için belirtilen amaç yerleşimlerin güvenliği ve refahı.",
 "FalseFalse|Lords' Alliance bir krallık mı?": "Lords' Alliance, yerleşim koalisyonudur; bir realm değildir.",
 "FalseFalse|Neverwinter durumu nedir 1501?": "As of 1501 DR, Neverwinter is rebuilding.",
 "FalseFalse|Neverwinter hakkinda anlat": "Neverwinter is known for master crafts. Neverwinter is rebuilding. Dagult Neverember is the current Lord of Neverwinter. Neverwinter is a member of the Lords' Alliance.",
 "FalseFalse|Neverwinter reconstruction status": null,
 "FalseFalse|Neverwinter yeniden inşa ediliyor mu?": "Neverwinter yeniden inşa ediliyor.",
 "FalseFalse|Neverwinter?": null,
 "FalseFalse|Tell me about Neverwinter": "Neverwinter is known for master crafts. Neverwinter is rebuilding. Dagult Neverember is the current Lord of Neverwinter. Neverwinter is a member of the Lords' Alliance.",
 "FalseFalse|The North ve Sword Coast farklı mı?": "The North ve Sword Coast, kitabın bölge sınıflandırmasında ayrı bölgelerdir.",
 "FalseFalse|Waterdeep durum?": "Waterdeep's status is calm.",
 "FalseFalse|Waterdeep hukumdarı kim?": "Waterdeep kentinin güncel Lordu open lord.",
 "FalseFalse|What about Strahd?": null,
 "FalseFalse|What do you know about Waterdeep?": "Waterdeep is known as city of splendors. open lord is the current Lord of Waterdeep. Waterdeep's status is calm.",
 "FalseFalse|What is Neverwinter's current status in 1501 DR?": "As of 1501 DR, Neverwinter is rebuilding.",
 "FalseFalse|What is known about High Road?": "High Road is one of the North’s major trade routes. High Road's status is renewed. High Road is again safe to travel. High Road continues as Trade Way.",
 "FalseFalse|What is the purpose of the Lords' Alliance?": "The stated purpose of the Lords' Alliance includes settlement safety and prosperity.",
 "FalseFalse|Where does the High Road lead? Trade Way?": "High Road continues as Trade Way.",
 "FalseFalse|Who is Elara in Neverwinter?": null,
 "FalseFalse|Who leads Waterdeep?": "open lord is the current Lord of Waterdeep.",
 "FalseFalse|Who rules Neverwinter?": "Dagult Neverember is the current Lord of Neverwinter.",
 "FalseFalse|Who rules this city?": null,
 "FalseTrue|": null,
 "FalseTrue|   ": null,
 "FalseTrue|Bu şehri kim yönetiyor?": "Neverwinter kentinin güncel Lordu Dagult Neverember.",
 "FalseTrue|Describe the High Road.": "High Road is one of the North’s major trade routes. High Road's status is renewed. High Road is again safe to travel. High Road continues as Trade Way.",
 "FalseTrue|Does Dagult Neverember rule Neverwinter?": "Dagult Neverember is the current Lord of Neverwinter.",
 "FalseTrue|Does King Vharion rule Neverwinter?": null,
 "FalseTrue|Does Waterdeep continue as Neverwinter?": null,
 "FalseTrue|Does the High Road continue as the Trade Way?": "High Road continues as Trade Way.",
 "FalseTrue|Hello there": null,
 "FalseTrue|High Road is safe again?": null,
 "FalseTrue|High Road, Trade Way olarak mı devam ediyor?": "High Road, Trade Way olarak devam eder.",
 "FalseTrue|How far is the High Road from the Trade Way?": null,
 "FalseTrue|How many miles is Neverwinter?": null,
 "FalseTrue|Is Neverwinter a member of the Lords' Alliance?": "Neverwinter is a member of the Lords' Alliance.",
 "FalseTrue|Is Neverwinter in 1501 rebuilding?": "As of 1501 DR, Neverwinter is rebuilding.",
 "FalseTrue|Is Neverwinter part of the Lords' Alliance, and what is its goal?": "Neverwinter is a member of the Lords' Alliance. The stated purpose of the Lords' Alliance includes settlement safety and prosperity.",
 "FalseTrue|Is Neverwinter rebuilding?": "Neverwinter is rebuilding.",
 "FalseTrue|Is Neverwinter safe?": null,
 "FalseTrue|Is The North the same as the Sword Coast?": "The North is distinct from the Sword Coast in the book’s regional grouping.",
 "FalseTrue|Is the High Road safe now?": null,
 "FalseTrue|Is the Lords' Alliance a realm?": "The Lords' Alliance is a settlement coalition, not a realm.",
 "FalseTrue|Lords' Alliance amacı nedir?": "Lords' Alliance için belirtilen amaç yerleşimlerin güvenliği ve refahı.",
 "FalseTrue|Lords' Alliance bir krallık mı?": "Lords' Alliance, yerleşim koalisyonudur; bir realm değildir.",
 "FalseTrue|Neverwinter durumu nedir 1501?": "As of 1501 DR, Neverwinter is rebuilding.",
 "FalseTrue|Neverwinter hakkinda anlat": "Neverwinter is known for master crafts. Neverwinter is rebuilding. Dagult Neverember is the current Lord of Neverwinter. Neverwinter is a member of the Lords' Alliance.",
 "FalseTrue|Neverwinter reconstruction status": null,
 "FalseTrue|Neverwinter yeniden inşa ediliyor mu?": "Neverwinter yeniden inşa ediliyor.",
 "FalseTrue|Neverwinter?": null,
 "FalseTrue|Tell me about Neverwinter": "Neverwinter is known for master crafts. Neverwinter is rebuilding. Dagult Neverember is the current Lord of Neverwinter. Neverwinter is a member of the Lords' Alliance.",
 "FalseTrue|The North ve Sword Coast farklı mı?": "The North ve Sword Coast, kitabın bölge sınıflandırmasında ayrı bölgelerdir.",
 "FalseTrue|Waterdeep durum?": "Waterdeep's status is calm.",
 "FalseTrue|Waterdeep hukumdarı kim?": "Waterdeep kentinin güncel Lordu open lord.",
 "FalseTrue|What about Strahd?": null,
 "FalseTrue|What do you know about Waterdeep?": "Waterdeep is known as city of splendors. open lord is the current Lord of Waterdeep. Waterdeep's status is calm.",
 "FalseTrue|What is Neverwinter's current status in 1501 DR?": "As of 1501 DR, Neverwinter is rebuilding.",
 "FalseTrue|What is known about High Road?": "High Road is one of the North’s major trade routes. High Road's status is renewed. High Road is again safe to travel. High Road continues as Trade Way.",
 "FalseTrue|What is the purpose of the Lords' Alliance?": "The stated purpose of the Lords' Alliance includes settlement safety and prosperity.",
 "FalseTrue|Where does the High Road lead? Trade Way?": "High Road continues as Trade Way.",
 "FalseTrue|Who is Elara in Neverwinter?": null,
 "FalseTrue|Who leads Waterdeep?": "open lord is the current Lord of Waterdeep.",
 "FalseTrue|Who rules Neverwinter?": "Dagult Neverember is the current Lord of Neverwinter.",
 "FalseTrue|Who rules this city?": "Dagult Neverember is the current Lord of Neverwinter.",
 "TrueFalse|": null,
 "TrueFalse|   ": null,
 "TrueFalse|Bu şehri kim yönetiyor?": null,
 "TrueFalse|Describe the High Road.": "High Road is one of the North’s major trade routes. High Road's status is renewed. High Road is again safe to travel. High Road continues as Trade Way.",
 "TrueFalse|Does Dagult Neverember rule Neverwinter?": "Dagult Neverember is the current Lord of Neverwinter.",
 "TrueFalse|Does King Vharion rule Neverwinter?": null,
 "TrueFalse|Does Waterdeep continue as Neverwinter?": null,
 "TrueFalse|Does the High Road continue as the Trade Way?": "High Road continues as Trade Way.",
 "TrueFalse|Hello there": null,
 "TrueFalse|High Road is safe again?": null,
 "TrueFalse|High Road, Trade Way olarak mı devam ediyor?": "High Road, Trade Way olarak devam eder.",
 "TrueFalse|How far is the High Road from the Trade Way?": null,
 "TrueFalse|How many miles is Neverwinter?": null,
 "TrueFalse|Is Neverwinter a member of the Lords' Alliance?": "Neverwinter is a member of the Lords' Alliance.",
 "TrueFalse|Is Neverwinter in 1501 rebuilding?": "As of 1501 DR, Neverwinter is rebuilding.",
 "TrueFalse|Is Neverwinter part of the Lords' Alliance, and what is its goal?": "Neverwinter is a member of the Lords' Alliance. The stated purpose of the Lords' Alliance includes settlement safety and prosperity.",
 "TrueFalse|Is Neverwinter rebuilding?": "Neverwinter is rebuilding.",
 "TrueFalse|Is Neverwinter safe?": null,
 "TrueFalse|Is The North the same as the Sword Coast?": "The North is distinct from the Sword Coast in the book’s regional grouping.",
 "TrueFalse|Is the High Road safe now?": null,
 "TrueFalse|Is the Lords' Alliance a realm?": "The Lords' Alliance is a settlement coalition, not a realm.",
 "TrueFalse|Lords' Alliance amacı nedir?": "Lords' Alliance için belirtilen amaç yerleşimlerin güvenliği ve refahı.",
 "TrueFalse|Lords' Alliance bir krallık mı?": "Lords' Alliance, yerleşim koalisyonudur; bir realm değildir.",
 "TrueFalse|Neverwinter durumu nedir 1501?": "As of 1501 DR, Neverwinter is rebuilding.",
 "TrueFalse|Neverwinter hakkinda anlat": "Neverwinter is known for master crafts. Neverwinter is rebuilding. Dagult Neverember is the current Lord of Neverwinter. Neverwinter is a member of the Lords' Alliance.",
 "TrueFalse|Neverwinter reconstruction status": null,
 "TrueFalse|Neverwinter yeniden inşa ediliyor mu?": "Neverwinter yeniden inşa ediliyor.",
 "TrueFalse|Neverwinter?": null,
 "TrueFalse|Tell me about Neverwinter": "Neverwinter is known for master crafts. Neverwinter is rebuilding. Dagult Neverember is the current Lord of Neverwinter. Neverwinter is a member of the Lords' Alliance.",
 "TrueFalse|The North ve Sword Coast farklı mı?": "The North ve Sword Coast, kitabın bölge sınıflandırmasında ayrı bölgelerdir.",
 "TrueFalse|Waterdeep durum?": "Waterdeep's status is calm.",
 "TrueFalse|Waterdeep hukumdarı kim?": "Waterdeep kentinin güncel Lordu open lord.",
 "TrueFalse|What about Strahd?": null,
 "TrueFalse|What do you know about Waterdeep?": "Waterdeep is known as city of splendors. open lord is the current Lord of Waterdeep. Waterdeep's status is calm.",
 "TrueFalse|What is Neverwinter's current status in 1501 DR?": "As of 1501 DR, Neverwinter is rebuilding.",
 "TrueFalse|What is known about High Road?": "High Road is one of the North’s major trade routes. High Road's status is renewed. High Road is again safe to travel. High Road continues as Trade Way.",
 "TrueFalse|What is the purpose of the Lords' Alliance?": "The stated purpose of the Lords' Alliance includes settlement safety and prosperity.",
 "TrueFalse|Where does the High Road lead? Trade Way?": "High Road continues as Trade Way.",
 "TrueFalse|Who is Elara in Neverwinter?": null,
 "TrueFalse|Who leads Waterdeep?": "open lord is the current Lord of Waterdeep.",
 "TrueFalse|Who rules Neverwinter?": "Dagult Neverember is the current Lord of Neverwinter.",
 "TrueFalse|Who rules this city?": null,
 "TrueTrue|": null,
 "TrueTrue|   ": null,
 "TrueTrue|Bu şehri kim yönetiyor?": "Dagult Neverember is the current Lord of Neverwinter.",
 "TrueTrue|Describe the High Road.": "High Road is one of the North’s major trade routes. High Road's status is renewed. High Road is again safe to travel. High Road continues as Trade Way.",
 "TrueTrue|Does Dagult Neverember rule Neverwinter?": "Dagult Neverember is the current Lord of Neverwinter.",
 "TrueTrue|Does King Vharion rule Neverwinter?": null,
 "TrueTrue|Does Waterdeep continue as Neverwinter?": null,
 "TrueTrue|Does the High Road continue as the Trade Way?": "High Road continues as Trade Way.",
 "TrueTrue|Hello there": null,
 "TrueTrue|High Road is safe again?": null,
 "TrueTrue|High Road, Trade Way olarak mı devam ediyor?": "High Road, Trade Way olarak devam eder.",
 "TrueTrue|How far is the High Road from the Trade Way?": null,
 "TrueTrue|How many miles is Neverwinter?": null,
 "TrueTrue|Is Neverwinter a member of the Lords' Alliance?": "Neverwinter is a member of the Lords' Alliance.",
 "TrueTrue|Is Neverwinter in 1501 rebuilding?": "As of 1501 DR, Neverwinter is rebuilding.",
 "TrueTrue|Is Neverwinter part of the Lords' Alliance, and what is its goal?": "Neverwinter is a member of the Lords' Alliance. The stated purpose of the Lords' Alliance includes settlement safety and prosperity.",
 "TrueTrue|Is Neverwinter rebuilding?": "Neverwinter is rebuilding.",
 "TrueTrue|Is Neverwinter safe?": null,
 "TrueTrue|Is The North the same as the Sword Coast?": "The North is distinct from the Sword Coast in the book’s regional grouping.",
 "TrueTrue|Is the High Road safe now?": null,
 "TrueTrue|Is the Lords' Alliance a realm?": "The Lords' Alliance is a settlement coalition, not a realm.",
 "TrueTrue|Lords' Alliance amacı nedir?": "Lords' Alliance için belirtilen amaç yerleşimlerin güvenliği ve refahı.",
 "TrueTrue|Lords' Alliance bir krallık mı?": "Lords' Alliance, yerleşim koalisyonudur; bir realm değildir.",
 "TrueTrue|Neverwinter durumu nedir 1501?": "As of 1501 DR, Neverwinter is rebuilding.",
 "TrueTrue|Neverwinter hakkinda anlat": "Neverwinter is known for master crafts. Neverwinter is rebuilding. Dagult Neverember is the current Lord of Neverwinter. Neverwinter is a member of the Lords' Alliance.",
 "TrueTrue|Neverwinter reconstruction status": null,
 "TrueTrue|Neverwinter yeniden inşa ediliyor mu?": "Neverwinter yeniden inşa ediliyor.",
 "TrueTrue|Neverwinter?": null,
 "TrueTrue|Tell me about Neverwinter": "Neverwinter is known for master crafts. Neverwinter is rebuilding. Dagult Neverember is the current Lord of Neverwinter. Neverwinter is a member of the Lords' Alliance.",
 "TrueTrue|The North ve Sword Coast farklı mı?": "The North ve Sword Coast, kitabın bölge sınıflandırmasında ayrı bölgelerdir.",
 "TrueTrue|Waterdeep durum?": "Waterdeep's status is calm.",
 "TrueTrue|Waterdeep hukumdarı kim?": "Waterdeep kentinin güncel Lordu open lord.",
 "TrueTrue|What about Strahd?": null,
 "TrueTrue|What do you know about Waterdeep?": "Waterdeep is known as city of splendors. open lord is the current Lord of Waterdeep. Waterdeep's status is calm.",
 "TrueTrue|What is Neverwinter's current status in 1501 DR?": "As of 1501 DR, Neverwinter is rebuilding.",
 "TrueTrue|What is known about High Road?": "High Road is one of the North’s major trade routes. High Road's status is renewed. High Road is again safe to travel. High Road continues as Trade Way.",
 "TrueTrue|What is the purpose of the Lords' Alliance?": "The stated purpose of the Lords' Alliance includes settlement safety and prosperity.",
 "TrueTrue|Where does the High Road lead? Trade Way?": "High Road continues as Trade Way.",
 "TrueTrue|Who is Elara in Neverwinter?": null,
 "TrueTrue|Who leads Waterdeep?": "open lord is the current Lord of Waterdeep.",
 "TrueTrue|Who rules Neverwinter?": "Dagult Neverember is the current Lord of Neverwinter.",
 "TrueTrue|Who rules this city?": "Dagult Neverember is the current Lord of Neverwinter.",
 "no-context": null,
 "non-string": null
}
''')


def entity(entity_id, name, *aliases):
    return {"entity_id": entity_id, "canonical_name": name, "aliases": list(aliases)}


def lore_context(with_notes, diagnostics=True):
    def notes(text):
        return {"notes": text} if with_notes else {}

    context = game._empty_lore_authority_context()
    if diagnostics:
        context["diagnostics"] = {"query_intents": ["current_ruler"], "current_location_entity_id": "fr:city:neverwinter"}
    context["sections"]["verified_entities"] = [
        entity("fr:city:neverwinter", "Neverwinter"),
        entity("fr:person:dagult", "Dagult Neverember"),
        entity("fr:faction:lords_alliance", "Lords' Alliance"),
        entity("fr:road:high_road", "High Road"),
        entity("fr:road:trade_way", "Trade Way"),
        entity("fr:region:the_north", "The North"),
        entity("fr:region:sword_coast", "Sword Coast"),
        entity("fr:city:waterdeep", "Waterdeep"),
    ]
    context["sections"]["official_forgotten_realms_lore"] = [
        {"fact_id": "f:year", "subject_id": "fr:world:forgotten_realms", "predicate": "current_dr_year", "object_id_or_value": 1501},
        {"fact_id": "f:nw:status", "subject_id": "fr:city:neverwinter", "predicate": "current_status",
         "object_id_or_value": "rebuilding", **notes("Neverwinter is rebuilding.")},
        {"fact_id": "f:nw:lord", "subject_id": "fr:city:neverwinter", "predicate": "current_lord_id",
         "object_id_or_value": "fr:person:dagult", **notes("Dagult Neverember is the current Lord of Neverwinter.")},
        {"fact_id": "f:wd:lord", "subject_id": "fr:city:waterdeep", "predicate": "current_lord",
         "object_id_or_value": "open_lord"},
        {"fact_id": "f:wd:status", "subject_id": "fr:city:waterdeep", "predicate": "safety_status", "object_id_or_value": "calm"},
        {"fact_id": "f:wd:known", "subject_id": "fr:city:waterdeep", "predicate": "known_as", "object_id_or_value": "city_of_splendors"},
        {"fact_id": "f:la:form", "subject_id": "fr:faction:lords_alliance", "predicate": "political_form",
         "object_id_or_value": "settlement_coalition_not_a_realm", **notes("The Lords' Alliance is a settlement coalition.")},
        {"fact_id": "f:nw:member", "subject_id": "fr:city:neverwinter", "predicate": "member_of",
         "object_id_or_value": "fr:faction:lords_alliance"},
        {"fact_id": "f:la:purpose", "subject_id": "fr:faction:lords_alliance", "predicate": "purpose",
         "object_id_or_value": "settlement_safety_and_prosperity"},
        {"fact_id": "f:nw:known", "subject_id": "fr:city:neverwinter", "predicate": "known_for",
         "object_id_or_value": "master_crafts", **notes("Known for master crafts.")},
        {"fact_id": "f:hr:cont", "subject_id": "fr:road:high_road", "predicate": "continues_as",
         "object_id_or_value": "fr:road:trade_way"},
        {"fact_id": "f:hr:role", "subject_id": "fr:road:high_road", "predicate": "route_role",
         "object_id_or_value": "major_northern_trade_route"},
        {"fact_id": "f:hr:safe", "subject_id": "fr:road:high_road", "predicate": "safety_status", "object_id_or_value": "renewed"},
        {"fact_id": "fr:fact:high_road_safety_restored", "subject_id": "fr:road:high_road", "predicate": "safety_status",
         "object_id_or_value": "renewed"},
        {"fact_id": "f:north", "subject_id": "fr:region:the_north", "predicate": "distinct_from_region",
         "object_id_or_value": "fr:region:sword_coast"},
    ]
    return context


QUESTIONS = (
    "Is Neverwinter rebuilding?", "What is Neverwinter's current status in 1501 DR?", "Neverwinter durumu nedir 1501?",
    "Neverwinter yeniden inşa ediliyor mu?", "Does Dagult Neverember rule Neverwinter?", "Who rules Neverwinter?",
    "Who rules this city?", "Bu şehri kim yönetiyor?", "Who leads Waterdeep?", "Waterdeep hukumdarı kim?",
    "High Road, Trade Way olarak mı devam ediyor?", "Does the High Road continue as the Trade Way?",
    "How far is the High Road from the Trade Way?", "Where does the High Road lead? Trade Way?",
    "Is the Lords' Alliance a realm?", "Lords' Alliance bir krallık mı?",
    "Is Neverwinter a member of the Lords' Alliance?", "What is the purpose of the Lords' Alliance?",
    "Lords' Alliance amacı nedir?", "Is Neverwinter part of the Lords' Alliance, and what is its goal?",
    "Is The North the same as the Sword Coast?", "The North ve Sword Coast farklı mı?",
    "Tell me about Neverwinter", "What do you know about Waterdeep?", "Describe the High Road.", "Neverwinter hakkinda anlat",
    "What is known about High Road?", "Neverwinter?", "Is Neverwinter safe?", "Waterdeep durum?",
    "Is the High Road safe now?", "High Road is safe again?", "Who is Elara in Neverwinter?",
    "Does King Vharion rule Neverwinter?", "Hello there", "", "   ", "What about Strahd?", "Is Neverwinter in 1501 rebuilding?",
    "Neverwinter reconstruction status", "Does Waterdeep continue as Neverwinter?", "How many miles is Neverwinter?",
)


VARIANTS = ((True, True), (False, True), (True, False), (False, False))


class TestLoreAnswerCharacterization(unittest.TestCase):
    def answers(self):
        out = {}
        for with_notes, diagnostics in VARIANTS:
            context = lore_context(with_notes, diagnostics)
            world = {"locations": {}, "npcs": [], "features": []}
            for question in QUESTIONS:
                out[f"{with_notes}{diagnostics}|{question}"] = game._supported_lore_question_response(question, context, world)
        out["non-string"] = game._supported_lore_question_response(None, lore_context(True), {})
        out["no-context"] = game._supported_lore_question_response("Tell me about Neverwinter", None, None)
        return out

    def test_every_question_keeps_its_exact_answer(self):
        self.assertEqual(self.answers(), EXPECTED)
