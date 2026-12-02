"""One follow-up and one faction gate. No second adventure authority."""

from __future__ import annotations

from adventure.director import active_count, refresh


def maybe_follow_up(world, quest, *, bindings, rumor, evidence_id, campaign_id=""):
    if quest.get("follow_up_key"):
        return None
    if quest.get("status") not in {"COMPLETED", "FAILED"}:
        return None
    if active_count(world.get("quests", [])) > 1:
        return None
    from adventure.evidence import _downed_npcs
    if bindings.get("target_npc_id") in _downed_npcs(world):
        # D-290: a target that fell in the job does not block the follow-up; the next living person there takes its place.
        spare = _stand_in(world, bindings)
        if spare is None:
            return None
        bindings = {**bindings, "target_npc_id": spare}
    created = refresh(
        world,
        reason="adventure_completed" if quest["status"] == "COMPLETED" else "adventure_failed",
        trigger=f"follow:{quest['quest_id']}",
        source_id=bindings.get("source_npc_id"),
        bindings=bindings,
        rumor=rumor,
        evidence_id=evidence_id,
        campaign_id=campaign_id,
    )
    if created is None:
        return None
    quest["follow_up_key"] = created["opportunity_key"]
    return created


def _stand_in(world, bindings):
    from adventure.evidence import _downed_npcs
    down = _downed_npcs(world)
    places = bindings.get("location_ids") or []
    return next((
        npc["id"] for npc in world.get("npcs", [])
        if isinstance(npc, dict) and isinstance(npc.get("id"), str) and npc["id"] not in down
        and npc["id"] != bindings.get("source_npc_id") and npc.get("location") in places
    ), None)


def faction_gate(world, standing, *, threshold, bindings, rumor, evidence_id, campaign_id=""):
    if type(standing) is not int or standing < threshold:
        return None
    return refresh(
        world,
        reason="aftermath",
        trigger="faction-gate",
        source_id=bindings.get("source_npc_id"),
        bindings=bindings,
        rumor=rumor,
        evidence_id=evidence_id,
        campaign_id=campaign_id,
    )
