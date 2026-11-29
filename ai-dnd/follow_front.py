"""The front reading's follow turn (D-331, D-651): a listed person or a figure the line named is followed; with nobody
to follow and no door to go in by it answers nothing, so the narrator does."""
from __future__ import annotations

from typing import Any

import everyday_actions
import front_proposal
import grounded_action
import turn_close


def turn(session: Any, front: dict[str, Any], player_input: str) -> dict[str, Any] | None:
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
