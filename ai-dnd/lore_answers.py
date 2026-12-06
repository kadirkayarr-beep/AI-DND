"""Answers to lore questions, built only from loaded, structured facts matched to a query intent.

Split out of game_parts/lore._supported_lore_question_response (G4.2 batch C): intent, entity match, fact collection
and one answer step per question kind, tried in the same order as before. Engine names are read as game.<name>.
"""
import re
from dataclasses import dataclass
from typing import Any, NamedTuple

import game


@dataclass
class _Ask:
    normalized_input: Any
    query_intents: Any
    names_by_id: Any
    mentioned_ids: Any
    facts: Any
    canonical_names: Any
    is_turkish: Any


class _QuestionKinds(NamedTuple):
    distance: bool
    lord: bool
    route_continuation: bool
    political_form: bool
    rebuilding: bool


_OVERVIEW_PRIORITY = {
    "known_as": 0,
    "known_for": 1,
    "current_status": 2,
    "current_lord_id": 3,
    "current_lord": 3,
    "political_form": 4,
    "member_of": 5,
    "distinct_from_region": 5,
    "route_role": 5,
    "safety_status": 6,
    "continues_as": 7,
}


def _is_overview_request(player_input):
    return bool(re.search(
        r"\b(?:describe\w*|overview|summary|tell me(?: more)? about|"
        r"what is|what are|what about|what is known|what do you know|"
        r"genel bilgi|tasvir|hakkinda|anlat)\b",
        game._lore_guard_text(player_input),
        re.IGNORECASE,
    ))


def _is_question(player_input):
    return "?" in player_input or bool(re.match(
        r"^\s*(?:who|what|where|when|why|how|which|whose|"
        r"is|are|was|were|does|do|did|can|could|should|would|will|"
        r"kim|ne|nerede|hangi|neden|nasıl|nasil|mi|mı|mu|mü)\b",
        player_input,
        re.IGNORECASE,
    ))


def _query_intents(normalized_input, lore_context, is_overview_request):
    diagnostics = lore_context.get("diagnostics", {}) if isinstance(lore_context, dict) else {}
    query_intents = {
        intent
        for intent in diagnostics.get("query_intents", [])
        if isinstance(intent, str)
    } if isinstance(diagnostics, dict) else set()
    if is_overview_request:
        query_intents.add("overview")
    if re.search(
        r"\b(?:status|condition\w*|state|situation|rebuild\w*|"
        r"reconstruct\w*|reconstruction|under construction|durum\w*|"
        r"kosul\w*|yeniden insa)\b",
        normalized_input,
    ):
        query_intents.add("current_status")
    if re.search(
        r"\b(?:continu\w*|connect\w*|becom\w*|turn\w*|lead\w*|"
        r"join\w*|extend\w*|devam\w*|baglan\w*|donus\w*)\b",
        normalized_input,
    ):
        query_intents.add("route_continuation")
    return query_intents


def _here_entity_id(normalized_input, lore_context, names_by_id, query_intents):
    """The loaded current-location entity a "who rules here" question means, or None."""
    if "current_ruler" not in query_intents or not re.search(
        r"\b(?:this\s+(?:city|town|settlement)|current\s+"
        r"(?:city|town|settlement)|bu\s+(?:sehir|sehr|kent|yer)\w*|"
        r"burada\w*|here)\b",
        normalized_input,
    ):
        return None
    diagnostics = lore_context.get("diagnostics", {}) if isinstance(lore_context, dict) else {}
    current_location_entity_id = diagnostics.get("current_location_entity_id")
    if isinstance(current_location_entity_id, str) and current_location_entity_id in names_by_id:
        return current_location_entity_id
    return None


def _matched_entities(player_input, normalized_input, lore_context, world_state, query_intents):
    """(names_by_id, mentioned_ids) of the loaded entities the question names, or None when it names none or an unregistered one."""
    names_by_id, known_phrases, known_tokens = game._lore_entity_names(
        lore_context, world_state
    )
    if game._has_unregistered_narrative_entity(
        player_input,
        known_phrases,
        known_tokens,
    ):
        return None
    mentioned_ids = {
        entity_id
        for entity_id, names in names_by_id.items()
        if any(
            re.search(
                rf"(?<![a-z0-9]){re.escape(name)}(?![a-z0-9])",
                normalized_input,
            )
            for name in names
        )
    }
    current_location_entity_id = _here_entity_id(normalized_input, lore_context, names_by_id, query_intents)
    if current_location_entity_id is not None:
        mentioned_ids.add(current_location_entity_id)
    if not mentioned_ids:
        return None
    return names_by_id, mentioned_ids


def _loaded_facts(sections):
    facts = []
    for section_name in (
        "official_forgotten_realms_lore",
        "campaign_canon",
        "player_known_lore",
    ):
        items = sections.get(section_name, []) if isinstance(sections, dict) else []
        facts.extend(item for item in items if isinstance(item, dict))
    return facts


def _verified_names(sections):
    return {
        entity["entity_id"]: entity["canonical_name"]
        for entity in sections.get("verified_entities", [])
        if isinstance(entity, dict)
        and isinstance(entity.get("entity_id"), str)
        and isinstance(entity.get("canonical_name"), str)
        and entity["canonical_name"].strip()
    } if isinstance(sections, dict) else {}


def _add_location_names(canonical_names, world_state):
    for location_id, location in world_state.get("locations", {}).items():
        if isinstance(location, dict) and isinstance(location.get("name"), str):
            canonical_names.setdefault(location_id, location["name"])


def _add_collection_names(canonical_names, world_state):
    for collection in ("npcs", "features"):
        for entity in world_state.get(collection, []):
            if not isinstance(entity, dict) or not isinstance(entity.get("name"), str):
                continue
            entity_id = entity.get("id") or entity.get("feature_id")
            if isinstance(entity_id, str):
                canonical_names.setdefault(entity_id, entity["name"])


def _canonical_names(sections, world_state):
    canonical_names = _verified_names(sections)
    if isinstance(world_state, dict):
        _add_location_names(canonical_names, world_state)
        _add_collection_names(canonical_names, world_state)
    return canonical_names


def _is_turkish(player_input, normalized_input):
    return bool(
        re.search(r"[çğıöşüÇĞİÖŞÜ]", player_input)
        or re.search(
            r"\b(?:mi|mu|olarak|devam|yonet|hukumdar|gercekten|"
            r"yeniden|insaat)\b",
            normalized_input,
        )
    )


def _entity_name(ask, entity_id):
    if isinstance(entity_id, str) and entity_id in ask.canonical_names:
        return ask.canonical_names[entity_id]
    names = ask.names_by_id.get(entity_id, set())
    return min(names, key=lambda name: (len(name), name)) if names else None


def _display_fact_value(ask, value):
    if isinstance(value, str):
        verified_name = _entity_name(ask, value)
        if verified_name:
            return verified_name
        if value in ask.canonical_names:
            return ask.canonical_names[value]
        if ":" in value:
            return None
        return value.replace("_", " ")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    return None


def _loaded_year_mentioned(ask):
    match = re.search(r"\b(\d{4})\b", ask.normalized_input)
    if not match:
        return None
    for year_fact in ask.facts:
        if (
            year_fact.get("predicate") in {"current_dr_year", "present_year_dr"}
            and str(year_fact.get("object_id_or_value")) == match.group(1)
        ):
            return match.group(1)
    return None


def _render_status_fact(ask, subject_name, value, value_name, predicate, include_year):
    if ask.is_turkish:
        if value in {"rebuilding", "under_reconstruction"}:
            sentence = f"{subject_name} yeniden inşa ediliyor."
        else:
            sentence = f"{subject_name} için güncel durum: {value_name}."
        year = _loaded_year_mentioned(ask) if include_year else None
        return f"{year} DR itibarıyla {sentence}" if year else sentence
    if predicate == "current_status" and value == "rebuilding":
        sentence = f"{subject_name} is rebuilding."
    else:
        sentence = f"{subject_name}'s status is {value_name}."
    year = _loaded_year_mentioned(ask) if include_year else None
    return f"As of {year} DR, {sentence}" if year else sentence


def _render_loaded_fact(ask, fact, include_year=False):
    is_turkish = ask.is_turkish
    predicate = str(fact.get("predicate", "")).casefold()
    subject_name = _entity_name(ask, fact.get("subject_id"))
    value = fact.get("object_id_or_value")
    value_name = _display_fact_value(ask, value)
    if not subject_name or not value_name:
        return None
    if predicate == "safety_status" and fact.get("fact_id") == "fr:fact:high_road_safety_restored" and value == "renewed":
        return f"{subject_name} yeniden güvenle yolculuk edilebilir durumdadır." if is_turkish else f"{subject_name} is again safe to travel."
    if predicate in {"current_status"} or predicate.endswith("_status"):
        return _render_status_fact(ask, subject_name, value, value_name, predicate, include_year)
    return _render_naming_fact(ask, predicate, subject_name, value, value_name)


def _render_naming_fact(ask, predicate, subject_name, value, value_name):
    """Known-as, known-for, lord and membership statements; any other predicate goes on to the next renderer."""
    if predicate == "known_as":
        return f"{subject_name} is known as {value_name}."
    if predicate == "known_for":
        return f"{subject_name} is known for {value_name}."
    if predicate in {"current_lord_id", "current_lord"}:
        return f"{value_name} is the current Lord of {subject_name}."
    if predicate == "member_of":
        if ask.is_turkish:
            return f"{subject_name}, {value_name} üyesidir."
        alliance_name = (
            value_name
            if value_name.casefold().startswith("the ")
            else f"the {value_name}"
        )
        return f"{subject_name} is a member of {alliance_name}."
    return _render_region_fact(ask, predicate, subject_name, value, value_name)


def _render_region_fact(ask, predicate, subject_name, value, value_name):
    """Region and purpose statements; any other predicate goes on to the next renderer."""
    is_turkish = ask.is_turkish
    if predicate == "distinct_from_region":
        if is_turkish:
            return f"{subject_name} ve {value_name}, kitabın bölge sınıflandırmasında ayrı bölgelerdir."
        region_name = (
            value_name
            if value_name.casefold().startswith("the ")
            else f"the {value_name}"
        )
        return f"{subject_name} is distinct from {region_name} in the book’s regional grouping."
    if predicate == "purpose":
        if is_turkish:
            purpose = (
                "yerleşimlerin güvenliği ve refahı"
                if value == "settlement_safety_and_prosperity"
                else value_name
            )
            return f"{subject_name} için belirtilen amaç {purpose}."
        organization_name = (
            subject_name
            if subject_name.casefold().startswith("the ")
            else f"the {subject_name}"
        )
        return (
            f"The stated purpose of {organization_name} includes "
            f"{value_name}."
        )
    return _render_route_fact(ask, predicate, subject_name, value, value_name)


def _render_route_fact(ask, predicate, subject_name, value, value_name):
    """Route and political-form statements; any other predicate has no statement."""
    is_turkish = ask.is_turkish
    if predicate == "continues_as":
        if is_turkish:
            return f"{subject_name}, {value_name} olarak devam eder."
        return f"{subject_name} continues as {value_name}."
    if predicate == "route_role":
        if value == "major_northern_trade_route":
            return f"{subject_name}, Kuzey’in başlıca ticaret yollarından biridir." if is_turkish else f"{subject_name} is one of the North’s major trade routes."
        return f"{subject_name} is a {value_name}."
    if predicate == "political_form":
        if value == "settlement_coalition_not_a_realm":
            return f"{subject_name} is a settlement coalition, not a realm."
        return f"{subject_name}'s political form is {value_name}."
    return None


def _status_answer(ask):
    status_facts = [
        fact
        for fact in ask.facts
        if (
            str(fact.get("predicate", "")).casefold() == "current_status"
            or str(fact.get("predicate", "")).casefold().endswith("_status")
        )
        and fact.get("subject_id") in ask.mentioned_ids
    ]
    status_facts.sort(
        key=lambda fact: (
            0 if fact.get("predicate") == "current_status" else 1,
            str(fact.get("fact_id", "")),
        )
    )
    for fact in status_facts:
        response = _render_loaded_fact(ask, fact, include_year=True)
        if response:
            return response
    return None


def _route_answer(ask):
    mentioned_ids = ask.mentioned_ids
    route_facts = [
        fact
        for fact in ask.facts
        if fact.get("predicate") in {
            "continues_as",
            "connects_to",
            "leads_to",
            "joins",
            "turns_into",
            "extends_to",
        }
        and fact.get("subject_id") in mentioned_ids
        and (
            len(mentioned_ids) <= 1
            or mentioned_ids.issubset(
                {
                    fact.get("subject_id"),
                    fact.get("object_id_or_value"),
                }
            )
        )
    ]
    for fact in route_facts:
        notes = fact.get("notes")
        if isinstance(notes, str) and notes.strip():
            return notes.strip()
        response = _render_loaded_fact(ask, fact)
        if response:
            return response
    return None


def _statements_for(ask, predicate, with_object):
    """Every loaded statement of one predicate about the mentioned entities, once each, in fact order."""
    statements = []
    for fact in ask.facts:
        if (
            str(fact.get("predicate", "")).casefold() == predicate
            and fact.get("subject_id") in ask.mentioned_ids
            and (not with_object or fact.get("object_id_or_value") in ask.mentioned_ids)
        ):
            statement = _render_loaded_fact(ask, fact)
            if statement and statement not in statements:
                statements.append(statement)
    return statements


def _focused_answer(ask):
    """Membership and purpose questions: every matching loaded statement, joined."""
    normalized_input = ask.normalized_input
    membership_question = bool(re.search(
        r"\b(?:member(?:ship)?|belong\w*|part of|üye\w*|uye\w*)\b",
        normalized_input,
    ))
    purpose_question = bool(re.search(
        r"\b(?:purpose|goal\w*|aim\w*|amaç\w*|amac\w*|hedef\w*)\b",
        normalized_input,
    ))
    if not (membership_question or purpose_question):
        return None
    membership_statements = _statements_for(ask, "member_of", True) if membership_question else []
    purpose_statements = _statements_for(ask, "purpose", False) if purpose_question else []
    return " ".join(membership_statements + purpose_statements) or None


def _distinct_answer(ask):
    if not re.search(
        r"\b(?:same|identical|distinct|different|aynı|ayni|farklı|farkli)\b",
        ask.normalized_input,
    ):
        return None
    for fact in ask.facts:
        if (
            fact.get("predicate") == "distinct_from_region"
            and fact.get("subject_id") in ask.mentioned_ids
            and fact.get("object_id_or_value") in ask.mentioned_ids
        ):
            response = _render_loaded_fact(ask, fact)
            if response:
                return response
    return None


def _lord_answer(ask, fact, notes):
    subject_id = fact.get("subject_id")
    object_id = fact.get("object_id_or_value")
    predicate = str(fact.get("predicate", ""))
    if notes:
        return notes
    subject_name = _entity_name(ask, subject_id)
    object_name = _entity_name(ask, object_id)
    if (
        object_name is None
        and predicate == "current_lord"
        and isinstance(object_id, str)
        and ":" not in object_id
    ):
        object_name = object_id.replace("_", " ")
    if subject_name and object_name:
        if ask.is_turkish:
            return f"{subject_name} kentinin güncel Lordu {object_name}."
        return (
            f"{object_name} is the current Lord of {subject_name}."
        )
    return None


def _political_form_answer(ask, subject_id, object_id, notes):
    subject_name = _entity_name(ask, subject_id)
    if object_id == "settlement_coalition_not_a_realm" and subject_name:
        if ask.is_turkish:
            return (
                f"{subject_name}, yerleşim koalisyonudur; "
                "bir realm değildir."
            )
        display_name = (
            subject_name
            if subject_name.casefold().startswith("the ")
            else f"The {subject_name}"
        )
        return (
            f"{display_name} is a settlement coalition, not a realm."
        )
    if notes and not re.search(
        r"\b(?:normalized|institutional form)\b",
        game._lore_guard_text(notes),
    ):
        return notes
    return None


def _question_kinds(normalized_input):
    return _QuestionKinds(
        distance=bool(re.search(
            r"\b(?:distance|how far|how many\s+(?:miles?|kilometers?|"
            r"kilometres?|meters?|metres?)|miles?|kilometers?|"
            r"kilometres?|meters?|metres?|kac mil|kac kilometre|"
            r"ne kadar uzak|uzaklik)\b",
            normalized_input,
        )),
        lord=bool(re.search(
            r"\b(?:rule\w*|lord\w*|leader\w*|lead\w*|role\w*|position\w*|"
            r"hukumdar\w*|yonet\w*)\b",
            normalized_input,
        )),
        route_continuation=bool(re.search(
            r"\b(?:contin\w*|devam\w*)\b",
            normalized_input,
        )),
        political_form=bool(re.search(
            r"\b(?:realm|kingdom|country|nation|krallik|ulke|devlet)\b",
            normalized_input,
        )),
        rebuilding=bool(re.search(
            r"\b(?:rebuild\w*|reconstruction|yeniden insa|insaat)\b",
            normalized_input,
        )),
    )


def _lord_question_answer(ask, fact, notes, kinds):
    if not kinds.lord:
        return None
    if fact.get("object_id_or_value") in ask.mentioned_ids or re.search(
        r"\b(?:who|whose|kim(?:dir)?)\b", ask.normalized_input
    ):
        return _lord_answer(ask, fact, notes)
    return None


def _continues_question_answer(ask, fact, notes, kinds):
    subject_id = fact.get("subject_id")
    object_id = fact.get("object_id_or_value")
    if kinds.distance or not kinds.route_continuation or object_id not in ask.mentioned_ids:
        return None
    if notes:
        return notes
    subject_name = _entity_name(ask, subject_id)
    object_name = _entity_name(ask, object_id)
    if subject_name and object_name:
        if ask.is_turkish:
            return f"{subject_name}, {object_name} olarak devam eder."
        return f"{subject_name} continues as {object_name}."
    return None


def _rebuilding_question_answer(ask, fact, notes):
    subject_name = _entity_name(ask, fact.get("subject_id"))
    if subject_name and fact.get("object_id_or_value") in {"rebuilding", "under_reconstruction"}:
        if ask.is_turkish:
            return f"{subject_name} yeniden inşa ediliyor."
        return f"{subject_name} is rebuilding."
    if notes:
        return notes
    return None


def _fact_question_answer(ask, fact, kinds):
    """The answer one loaded fact gives to a lord, route, political form or rebuilding question, or None."""
    if fact.get("subject_id") not in ask.mentioned_ids:
        return None
    predicate = str(fact.get("predicate", ""))
    notes = fact.get("notes")
    notes = notes.strip() if isinstance(notes, str) else ""
    if predicate in {"current_lord_id", "current_lord"}:
        return _lord_question_answer(ask, fact, notes, kinds)
    if predicate == "continues_as":
        return _continues_question_answer(ask, fact, notes, kinds)
    if predicate == "political_form" and kinds.political_form:
        return _political_form_answer(ask, fact.get("subject_id"), fact.get("object_id_or_value"), notes)
    if predicate == "current_status" and kinds.rebuilding:
        return _rebuilding_question_answer(ask, fact, notes)
    return None


def _question_fact_answer(ask):
    """The first loaded fact that answers a lord, route, political form or rebuilding question."""
    kinds = _question_kinds(ask.normalized_input)
    for fact in ask.facts:
        answer = _fact_question_answer(ask, fact, kinds)
        if answer:
            return answer
    return None


def _overview_answer(ask):
    overview_facts = [
        fact
        for fact in ask.facts
        if fact.get("subject_id") in ask.mentioned_ids
        and fact.get("predicate") in _OVERVIEW_PRIORITY
    ]
    overview_facts.sort(
        key=lambda fact: (
            _OVERVIEW_PRIORITY.get(fact.get("predicate"), 99),
            str(fact.get("fact_id", "")),
        )
    )
    statements = []
    for fact in overview_facts[:4]:
        statement = _render_loaded_fact(ask, fact)
        if statement and statement not in statements:
            statements.append(statement)
    if statements:
        return " ".join(statements)
    return None


def _build_ask(player_input, lore_context, world_state):
    """The _Ask of an answerable lore question, or None when the input is none or names no loaded entity."""
    if not isinstance(player_input, str) or not player_input.strip():
        return None
    is_overview_request = _is_overview_request(player_input)
    if not is_overview_request and not _is_question(player_input):
        return None

    normalized_input = game._lore_guard_text(player_input)
    query_intents = _query_intents(normalized_input, lore_context, is_overview_request)
    matched = _matched_entities(player_input, normalized_input, lore_context, world_state, query_intents)
    if matched is None:
        return None
    names_by_id, mentioned_ids = matched
    sections = lore_context.get("sections", {}) if isinstance(lore_context, dict) else {}
    return _Ask(normalized_input, query_intents, names_by_id, mentioned_ids, _loaded_facts(sections),
                _canonical_names(sections, world_state), _is_turkish(player_input, normalized_input))


def supported_response(player_input, lore_context, world_state):
    ask = _build_ask(player_input, lore_context, world_state)
    if ask is None:
        return None
    query_intents = ask.query_intents
    if "current_status" in query_intents:
        response = _status_answer(ask)
        if response:
            return response
    if "route_continuation" in query_intents:
        response = _route_answer(ask)
        if response:
            return response
    for answer_step in (_focused_answer, _distinct_answer, _question_fact_answer):
        response = answer_step(ask)
        if response:
            return response
    if "overview" in query_intents:
        return _overview_answer(ask)
    return None
