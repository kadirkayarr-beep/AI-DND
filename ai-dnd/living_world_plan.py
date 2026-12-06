"""Helpers of the living-world turn planner, split out of game_parts/living_world_turn (G4.4 growth fix).

Each helper holds one phase of the old long functions, tried in the same order as before. Engine names are read as game.<name>.
"""
import re
from typing import Any

import game
import living_world
import interaction_adventure
import local_dialogue
import talk_front


def _lw_procedural_listed_ids(entities):
    return (
        entity["id"] for entity in entities
        if isinstance(entity, dict)
        and entity.get("reality_layer") == "PROCEDURAL_LOCAL_FICTION"
        and isinstance(entity.get("id"), str)
    )


def _lw_anchored_scene_intent(player_input, interaction_mode, scene_exploration_question, anchored_structure, affirmative_anchored_inspection):
    """(scene intent, whether an anchored structure turn must not name a scene action)."""
    scene_intent = living_world.affirmative_scene_intent(player_input, interaction_mode)
    suppress_anchored_action = False
    if anchored_structure:
        if affirmative_anchored_inspection:
            scene_intent = ("inspect", player_input)
        elif not scene_exploration_question:
            scene_intent = None
            suppress_anchored_action = True
    return scene_intent, suppress_anchored_action


def _lw_presence_asked_of_person(action, interaction_mode):
    return (action == "presence" and interaction_mode == "ask_dm"
            and (_front_say := talk_front.current(game._session())) is not None
            and _front_say.get("asks") == "person" and talk_front.spoken_to(_front_say, game.active_npcs()) is not None)


def _lw_narrow_action(action, scene_intent, interaction_mode):
    """The scene action after the front reading, the scene intent and the interaction mode have had their say."""
    if action == "sit" and (getattr(game._session(), "_front_read", None) or {"kind": "sit"})["kind"] != "sit":
        action = None  # a line read as something else only has the word otur in it
    if scene_intent is None and action == "enter":
        action = None
    if interaction_mode == "say" or (interaction_mode == "ask_dm" and action not in {"presence", "look"}):
        action = None
    if _lw_presence_asked_of_person(action, interaction_mode):
        action = None  # D-326: "Çavuş, bu gece kim var?" is asked of the person the reading names, not a scene list
    return action


def _lw_names_inspection(suppress_anchored_action, interaction_mode, action_input):
    return bool(
        not suppress_anchored_action
        and
        interaction_mode not in {"say", "ask_dm"}
        and isinstance(action_input, str)
        and re.search(r"(?:incel\w*|gözden geçir\w*|inspect|examine)", action_input, re.IGNORECASE)
        and not re.search(r"(?:perception|investigation|algı kontrolü|araştırma kontrolü)", action_input, re.IGNORECASE)
    )


def _lw_existing_tavern_id(current):
    """The id of the tavern at the root of the current place (opened for entry), or None."""
    root_location = current
    while game._engine_location_parent(root_location):
        root_location = game._engine_location_parent(root_location)
    existing_tavern = game._ensure_local_tavern(
        root_location, open_for_entry=True
    )
    return existing_tavern.get("id") if existing_tavern else None


def _lw_chosen_destination(current, target_id, named_candidate, named_record, explicit_tavern_target):
    """The destination an entry names by target, by an existing canonical place or by a tavern reference, or None."""
    if target_id is not None:
        return target_id
    if (isinstance(named_record, dict)
            and named_record.get("reality_layer") == "PROCEDURAL_LOCAL_FICTION"):
        # An existing canonical destination wins over a generic venue noun.
        # Never substitute/create another inn for a named shop or locked door.
        return named_candidate
    if explicit_tavern_target:
        return _lw_existing_tavern_id(current)
    return None


def _lw_enters_child_place(candidate, current, candidate_record):
    return bool(
        candidate
        and candidate != current
        and isinstance(candidate_record, dict)
        and candidate_record.get("reality_layer") == "PROCEDURAL_LOCAL_FICTION"
        and candidate_record.get("parent_location_id") == current
    )


def _lw_enter_existing_direct(candidate, player_input):
    import grounded_action
    entry: Any = grounded_action.enter_existing_place(game._session(), candidate, player_input)
    return {
        "action": "enter",
        "status": entry["status"],
        "success": entry["status"] == "completed",
        "target_id": candidate,
        "state_changes": [],
        "direct_response": entry["text"],
        **({"arrival_narration": entry["arrival_narration"]} if entry.get("arrival_narration") else {}),
    }


def _lw_enter_outcome(current, direct, candidate, candidate_record, explicit_tavern_target, player_input, world_state):
    if _lw_enters_child_place(candidate, current, candidate_record):
        return _lw_enter_existing_direct(candidate, player_input)
    if direct is not None:
        return direct
    if candidate == current and isinstance(candidate_record, dict):
        return {
            "action": "enter",
            "status": "already_inside",
            "success": True,
            "target_id": candidate,
            "state_changes": [],
            "direct_response": (
                "Zaten buradasın. "
                + game._scene_presence_text(candidate)
            ),
        }
    if (
        isinstance(world_state.get("locations", {}).get(current), dict)
        and world_state["locations"][current].get("scene_kind") == "tavern"
    ):
        return {
            "action": "enter",
            "status": "already_inside",
            "success": True,
            "target_id": current,
            "state_changes": [],
            "direct_response": (
                "Zaten içeridesin. "
                + game._scene_presence_text(current)
            ),
        }
    if explicit_tavern_target:
        return {
            "action": "enter",
            "status": "unresolved",
            "success": False,
            "state_changes": [],
            "direct_response": "Girebileceğin belirgin bir yer göremiyorsun.",
        }
    return direct


def _lw_plan_gates(player_input, target_id, interaction_mode, world_state):
    """(early result or the fall-through marker, anchored structure, affirmative inspection, exploratory question)."""
    if (getattr(game._session(), "_front_read", None) or {}).get("kind") in game._PLANNER_STAYS_OUT:
        return game._lw_no_plan(), None, None, None
    anchored_structure = living_world.is_anchored_structure_inquiry(player_input)
    affirmative_anchored_inspection = (
        anchored_structure
        and living_world.affirmative_structure_inspection(
            player_input, interaction_mode
        )
    )
    # LR00 fix: a turn the grounded owner will take must not get this planner's
    # side effects first (a tavern created by a tavern search, a person made
    # the active interlocutor by an approach). The dry run writes nothing.
    import grounded_action
    if not affirmative_anchored_inspection and grounded_action.resolve_turn(
        game._session(), player_input, interaction_mode=interaction_mode, target_id=target_id, dry_run=True,
    ):
        return game._lw_no_plan(), None, None, None
    exploratory_structure_question = living_world.is_exploratory_structure_question(
        player_input, interaction_mode
    )
    _exit = game._lw_anchored_exit(affirmative_anchored_inspection=affirmative_anchored_inspection, anchored_structure=anchored_structure, exploratory_structure_question=exploratory_structure_question, interaction_mode=interaction_mode)
    if _exit is not game._TURN_FALL_THROUGH:
        return _exit, None, None, None
    if (not world_state.get("combat", {}).get("active")
            and interaction_adventure.hint(player_input) == "plan"):
        # Planning is not a scene visit, merchant discovery or clock consumer.
        return game._lw_no_plan(), None, None, None
    return game._TURN_FALL_THROUGH, anchored_structure, affirmative_anchored_inspection, exploratory_structure_question


def _lw_plan_searches(action, current, interaction_mode, player_input, target_id):
    """(merchant search, tavern search, scene attention) the turn's words ask for."""
    shop_request = (
        interaction_mode not in {"say", "ask_dm"}
        and target_id is None
        and game._explicit_campaign_shop_request(player_input)
    )
    normalized_input = game._normalize_turkish_typos(str(player_input))
    explicit_local_npc_reference = game._lw_explicit_npc_ref(current=current, player_input=player_input)
    addressed_local_dialogue = game._lw_addressed_dialogue(explicit_local_npc_reference=explicit_local_npc_reference, interaction_mode=interaction_mode, normalized_input=normalized_input, player_input=player_input, target_id=target_id)
    tavern_search = game._lw_tavern_search(addressed_local_dialogue=addressed_local_dialogue, current=current, interaction_mode=interaction_mode, normalized_input=normalized_input, player_input=player_input, shop_request=shop_request)
    merchant_search = (
        interaction_mode not in {"say", "ask_dm"}
        and not shop_request
        and not addressed_local_dialogue
        and living_world.is_merchant_search(player_input)
    )
    scene_attention = game._lw_scene_attention(action=action, merchant_search=merchant_search, player_input=player_input, tavern_search=tavern_search)
    return merchant_search, tavern_search, scene_attention


def _lw_first_direct(action_input, combat, current, interaction_mode, tavern_search, world_state):
    """The direct result of an anchored structure look, or of a tavern search when that gave none."""
    direct = None
    if (
        not combat.get("active")
        and living_world.is_anchored_structure_inquiry(action_input)
    ):
        direct = game._observe_anchored_structure(action_input, interaction_mode)
    if not combat.get("active") and direct is None and tavern_search:
        direct = game._lw_local_tavern_direct(current, world_state, direct)
    return direct


def _lw_world_subject_question(interaction_mode, action_input):
    return interaction_mode == "ask_dm" or (
        interaction_mode != "say" and local_dialogue.is_world_subject_question(action_input)
    )


def _lw_plan_directs(action, action_input, combat, current, entry_text, interaction_mode, merchant_search, player_input, scene_exploration_question, scene_intent, tavern_search, target_id, targetless_entry_reference, turn_index, world_state):
    """(direct result, resolved npc, deferred referent id) of the local actions this turn names, in the old order."""
    direct = _lw_first_direct(action_input, combat, current, interaction_mode, tavern_search, world_state)
    resolved_npc = None
    deferred_referent_id = None

    direct = game._lw_merchant_direct(combat=combat, current=current, direct=direct, merchant_search=merchant_search, turn_index=turn_index, world_state=world_state)

    if not combat.get("active") and action == "enter":
        direct = game._lw_enter_direct(current, direct, entry_text, player_input, target_id, targetless_entry_reference, world_state)

    if not combat.get("active") and action == "exit":
        direct = game._lw_exit_direct(current, direct, turn_index, world_state)

    deferred_referent_id, direct, resolved_npc = game._lw_scene_referent(action=action, action_input=action_input, combat=combat, current=current, deferred_referent_id=deferred_referent_id, direct=direct, resolved_npc=resolved_npc, scene_intent=scene_intent, turn_index=turn_index, world_state=world_state)

    world_subject_question = _lw_world_subject_question(interaction_mode, action_input)
    direct, resolved_npc = game._lw_scene_answer(action=action, action_input=action_input, combat=combat, deferred_referent_id=deferred_referent_id, direct=direct, interaction_mode=interaction_mode, resolved_npc=resolved_npc, scene_exploration_question=scene_exploration_question, target_id=target_id, world_subject_question=world_subject_question)

    direct = game._lw_presence_look(action=action, action_input=action_input, combat=combat, current=current, direct=direct, player_input=player_input, resolved_npc=resolved_npc, target_id=target_id, turn_index=turn_index, world_state=world_state)
    return direct, resolved_npc, deferred_referent_id
