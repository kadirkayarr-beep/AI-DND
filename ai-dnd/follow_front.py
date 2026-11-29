"""The front reading's follow turn (D-331, D-651): nobody to follow or no door to go in by answers nothing."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

import everyday_actions
import front_proposal
import grounded_action
import turn_close

if TYPE_CHECKING:
    from game import GameSession


def turn(session: GameSession, front: dict[str, Any], player_input: str) -> dict[str, Any] | None:
    """Follow the listed person or figure; None when nobody is found, so the narrator answers."""
    front_proposal.note(session, "front:follow", reached=True)
    world = session.world_state
    flags = world.setdefault("flags", {})
    outcome = everyday_actions.follow_route(world, front, turn=int(flags.get("turn_index", 0)) + 1)
    if outcome is None:
        return None
    if outcome["place_id"]:
        grounded_action.note_last(world, outcome["place_id"])  # "oraya" now means the door the figure went in by
    turn_close.advance(world)
    turn_close.record_exchange(session.messages, player_input, outcome["text"])
    return {"messages": session.messages, "narration": outcome["text"], "model_calls": 1,
            "action_result": {"action": "everyday_action", "kind": "follow", "status": "resolved",
                              "success": True, "state_changes": [], "direct_response": outcome["text"],
                              **({"npc_id": outcome["npc_id"]} if outcome["npc_id"] else {}),
                              **({"place_id": outcome["place_id"]} if outcome["place_id"] else {})}}
