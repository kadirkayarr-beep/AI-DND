"""The resolution half of the weapon attack (D-655): one resolved attack, from the roll to the receipt.

Split out of `weapon_attack` as a pure move. Everything this half takes from the first half is read as `wa.<name>` at
call time, so a patch on `weapon_attack` still reaches it. Import `weapon_attack`, not this module.
"""
import copy
import re
from dataclasses import dataclass, field
from typing import Any, cast

import barbarian_rage
import character_progression
import fighter_features
import item_use
import monk_features
import paladin_features
import rogue_features
from core_resolution import resolve_attack_roll
from weapon_catalog import lookup

Session = Any  # the game session
Data = dict[str, Any]


@dataclass
class _Outcome:
    """What one resolved attack has produced so far."""

    attacker: Data
    defender: Data
    hp_before: int
    special: bool
    resolution: Data | None = None
    unarmed_save: Data | None = None
    hit: bool = False
    critical: bool = False
    graze: bool = False
    damage_rolls: list[Data] = field(default_factory=list)
    components: list[Data] = field(default_factory=list)
    species_effects: list[Data] = field(default_factory=list)
    additional_effects: list[Data] = field(default_factory=list)
    sneak: Data | None = None
    grouped: dict[str, int] = field(default_factory=dict)
    raw_grouped: dict[str, int] = field(default_factory=dict)
    deflected: Data | None = None
    damage_instances: list[Data] = field(default_factory=list)
    damage: int = 0
    hp_after: int = 0
    hp_result: Data = field(default_factory=dict)
    mastery_result: Data | None = None


def _roll_unarmed_save(session: Session, c: Data, out: _Outcome) -> None:
    dc = 8 + c["ability_modifier"] + c["proficiency_bonus"]
    out.unarmed_save = wa.save(
        session,
        c["target_id"],
        ("strength", "dexterity"),
        dc,
        c["choice"].get("target_save_ability"),
    )
    out.hit = cast(Data, out.unarmed_save)["outcome"] == "FAILURE"
    out.critical = False


def _start_reckless(session: Session, c: Data, out: _Outcome) -> None:
    actor = c["actor_id"]
    if c["choice"].get("reckless_attack"):
        wa.effect(session, "reckless_attack", actor, actor)
        if (
            actor == "player"
            and character_progression.berserker_eligible(
                out.attacker,
                session.world_state,
            )
            and barbarian_rage.active(session)
        ):
            wa.turn_state(session, actor)["frenzy_eligible"] = True


def _is_critical(c: Data, out: _Outcome, resolution: Data) -> bool:
    threshold = (
        fighter_features.critical_threshold(out.attacker)
        if c["actor_id"] == "player"
        else 20
    )
    return bool(
        out.hit
        and (
            resolution["selected_roll"] >= threshold
            or (
                c["spatial"]["distance_ft"] <= 5
                and set(c["target_conditions"]) & {"unconscious", "paralyzed"}
            )
        ),
    )


def _roll_attack(session: Session, c: Data, out: _Outcome) -> None:
    actor = c["actor_id"]
    _start_reckless(session, c, out)
    import spell_concentration

    bless = spell_concentration.bless_roll(
        session,
        actor,
    )  # Bless: +1d4 to the attack roll (4C.4b)
    resolution = out.resolution = resolve_attack_roll(
        roll_fn=session.roll_attack if actor == "player" else session.roll_d20,
        attack_bonus=c["attack_bonus"] + (bless or 0),
        target_ac=c["target_ac"],
        advantage=bool(c["advantage_sources"]),
        disadvantage=bool(c["disadvantage_sources"]),
        actor_id=actor,
        target_id=c["target_id"],
    )
    if bless is not None:
        resolution["bless_roll"] = bless
    out.hit = resolution["outcome"] != "MISS" and not c["auto_miss"]
    if actor == "player":
        rogue_features.spend_steady_aim(session)
    out.critical = _is_critical(c, out, resolution)


def _roll_weapon_dice(session: Session, c: Data, out: _Outcome, flat: int) -> int:
    weapon, actor = c["weapon"], c["actor_id"]
    die = c["damage_die"]
    if (
        weapon.get("grip") == 2
        and "versatile" in weapon["properties"]
        and c["mode"] == "melee"
    ):
        die = weapon["versatile_damage_die"]
    count = c["damage_dice"] * (2 if out.critical else 1)
    rolls = []
    raw = max(0, session.roll_damage(die, count, flat, rolls=rolls))
    entry = {"source": "weapon", "die": die, "count": count, "rolls": rolls}
    counted = (
        fighter_features.great_weapon_rolls(out.attacker, weapon, c["mode"], rolls)
        if actor == "player"
        else None
    )
    if counted is not None:
        raw += sum(counted) - sum(rolls)
        entry.update(rolls=counted, natural_rolls=rolls)
    out.damage_rolls.append(entry)
    return raw


def _add_weapon_damage(session: Session, c: Data, out: _Outcome) -> None:
    weapon, actor, attacker = c["weapon"], c["actor_id"], out.attacker
    modifier = c["rules"].get("damage_modifier", c["ability_modifier"])
    wa.integer(modifier, "damage modifier")
    if c["origin"] in {"light", "nick", "cleave"} and not (
        actor == "player"
        and fighter_features.light_attack_keeps_modifier(attacker, c["origin"])
    ):
        modifier = min(0, modifier)
    fixed = weapon.get("fixed_damage")
    if fixed is not None and not c["unarmed"]:
        modifier = 0  # Blowgun's fixed damage has no ability modifier.
    rage_bonus = (
        barbarian_rage.damage_bonus(session, c["ability"]) if actor == "player" else 0
    )
    flat = modifier + weapon["magic_damage_bonus"] + c["damage_adjustment"] + rage_bonus
    if fixed is not None:
        raw = max(0, fixed + flat)
    else:
        raw = _roll_weapon_dice(session, c, out, flat)
    out.components.append({"damage_type": weapon["damage_type"], "raw_damage": raw})


def _add_frenzy_damage(session: Session, c: Data, out: _Outcome) -> None:
    actor = c["actor_id"]
    sequence = wa.sequence_snapshot(session, actor)
    if (
        actor == "player"
        and c["ability"] == "strength"
        and session.world_state["combat"].get("current_actor_id") == "player"
        and character_progression.berserker_eligible(out.attacker, session.world_state)
        and barbarian_rage.active(session)
        and sequence.get("frenzy_eligible") is True
        and "frenzy_used" not in sequence
    ):
        count = barbarian_rage.damage_bonus(session, "strength") * (
            2 if out.critical else 1
        )
        rolls = []
        raw = session.roll_damage(6, count, 0, rolls=rolls)
        out.damage_rolls.append(
            {"source": "frenzy", "die": 6, "count": count, "rolls": rolls},
        )
        out.components.append(
            {"damage_type": c["weapon"]["damage_type"], "raw_damage": raw},
        )
        wa.turn_state(session, actor)["frenzy_used"] = True


def _add_additional_damage(session: Session, c: Data, out: _Outcome) -> None:
    for extra in c["rules"].get("additional_damage", []):
        count = extra.get("damage_dice", 0) * (
            2 if out.critical and extra.get("critical_doublable", True) else 1
        )
        rolls = []
        raw = max(
            0,
            session.roll_damage(
                extra.get("damage_die", 0),
                count,
                extra.get("modifier", 0),
                rolls=rolls,
            ),
        )
        out.damage_rolls.append(
            {
                "source": extra["source"],
                "die": extra.get("damage_die", 0),
                "count": count,
                "rolls": rolls,
            },
        )
        out.components.append({"damage_type": extra["damage_type"], "raw_damage": raw})


def _add_sneak_damage(session: Session, c: Data, out: _Outcome) -> None:
    sneak = out.sneak = rogue_features.sneak_attack(session, c, out.critical)
    if sneak:
        rolls = []
        raw = session.roll_damage(
            sneak["die"],
            sneak["count"],
            sneak["surprising_strikes"],
            rolls=rolls,
        )
        out.damage_rolls.append(
            {
                "source": "sneak_attack",
                "die": sneak["die"],
                "count": sneak["count"],
                "rolls": rolls,
            },
        )
        out.components.append(
            {"damage_type": c["weapon"]["damage_type"], "raw_damage": raw},
        )


def _add_species_damage(session: Session, c: Data, out: _Outcome) -> None:
    pre_species = {}
    for entry in out.components:
        pre_species[entry["damage_type"]] = (
            pre_species.get(entry["damage_type"], 0) + entry["raw_damage"]
        )
    # Giant Ancestry needs the hit to deal damage (PHB 2024 "hit ... and deal damage"; D-197).
    deals_damage = any(
        wa.mitigate(session, c["target_id"], kind, amount)["final_damage"] > 0
        for kind, amount in pre_species.items()
    )
    _, out.species_effects = session._apply_species_on_hit_effects(
        out.defender,
        critical=out.critical,
        deals_damage=deals_damage,
    )
    for entry in out.species_effects:
        if entry.get("damage"):
            out.components.append(
                {"damage_type": entry["damage_type"], "raw_damage": entry["damage"]},
            )
            if entry.get("raw_rolls"):
                out.damage_rolls.append(
                    {
                        "source": entry["trait"],
                        "die": entry["damage_die"],
                        "count": len(entry["raw_rolls"]),
                        "raw_rolls": entry["raw_rolls"],
                        "modifier": 0,
                        "damage_type": entry["damage_type"],
                    },
                )


def _roll_hit_damage(session: Session, c: Data, out: _Outcome) -> None:
    _add_weapon_damage(session, c, out)
    _add_frenzy_damage(session, c, out)
    _add_additional_damage(session, c, out)
    if c["actor_id"] == "player":
        _add_sneak_damage(session, c, out)
        _add_species_damage(session, c, out)


def _group_damage(out: _Outcome) -> None:
    for entry in out.components:
        out.grouped[entry["damage_type"]] = (
            out.grouped.get(entry["damage_type"], 0) + entry["raw_damage"]
        )
    out.raw_grouped = dict(out.grouped)


def _reduce_for_player(session: Session, c: Data, out: _Outcome) -> None:
    grouped = out.grouped
    reduced, flat_effects = session._reduce_attack_damage_to_player(
        sum(grouped.values()),
    )
    out.species_effects.extend(flat_effects)
    reduced, dodged = rogue_features.uncanny_dodge(session, c, out.hit, reduced)
    out.additional_effects.extend(dodged)
    if out.hit:
        reduced, out.deflected = monk_features.deflect_attacks(
            session,
            c,
            reduced,
            grouped,
        )
    remaining_reduction = sum(grouped.values()) - reduced
    for kind in grouped:
        applied = min(grouped[kind], remaining_reduction)
        grouped[kind] -= applied
        remaining_reduction -= applied


def _damage_player(session: Session, c: Data, out: _Outcome) -> None:
    actor, damage = c["actor_id"], out.damage
    out.hp_result = hp_result = session._apply_attack_damage_to_player(
        damage,
        out.critical,
        out.hit or out.graze,
    )
    out.species_effects.extend(hp_result["species_effects"])
    # Storm's Thunder answers a creature's damage (D-132); a death rollback restored the fight, nothing answers.
    if actor != "player" and not (hp_result.get("death_resolution") or {}).get(
        "rolled_back",
    ):
        out.species_effects.extend(
            session._storm_thunder_reaction(
                out.attacker,
                damage,
                c["spatial"]["distance_ft"],
            ),
        )
    out.hp_after = session.character["current_hp"]
    if out.deflected:
        out.additional_effects.append(out.deflected)
        out.additional_effects.extend(
            monk_features.redirect(
                session,
                c,
                out.deflected,
                damage,
                max(out.raw_grouped, key=lambda name: out.raw_grouped[name]),
            ),
        )


def _mitigate_groups(session: Session, c: Data, out: _Outcome) -> None:
    for kind, amount in out.grouped.items():
        instance = wa.mitigate(session, c["target_id"], kind, amount, graze=out.graze)
        instance.update(
            raw_damage=out.raw_grouped[kind],
            pre_resistance_damage=amount,
            flat_reduction=out.raw_grouped[kind] - amount,
        )
        out.damage_instances.append(instance)
    out.damage = sum(entry["final_damage"] for entry in out.damage_instances)


def _damage_target(session: Session, c: Data, out: _Outcome) -> None:
    if c["target_id"] == "player":
        _damage_player(session, c, out)
    else:
        out.hp_after = session.apply_npc_damage(
            out.defender,
            out.damage,
            knock_out=wa._spares(c, c["actor_id"], out.defender),
        )
        out.hp_result = {"hp_damage": out.damage, "death_resolution": None}


def _apply_unarmed_option(session: Session, c: Data, out: _Outcome) -> None:
    actor, target, attacker, defender = (
        c["actor_id"],
        c["target_id"],
        out.attacker,
        out.defender,
    )
    if c["unarmed_option"] == "grapple":
        wa.add_condition(defender, "grappled")
        defender["grappled_by"] = actor
        defender["grapple_escape_dc"] = (
            8 + c["ability_modifier"] + c["proficiency_bonus"]
        )
        hands = wa.equipment(session, actor, attacker)
        free = next(hand for hand, value in hands.items() if value is None)
        hands[free] = f"grapple:{target}"
        out.additional_effects.append(
            {
                "kind": "grapple",
                "applied": True,
                "escape_dc": defender["grapple_escape_dc"],
                "hand": free,
            },
        )
    elif c["choice"].get("shove_option", "prone") == "push":
        out.additional_effects.append(wa.push(session, actor, target, 5, size_limit=None))
    else:
        wa.add_condition(defender, "prone")
        out.additional_effects.append({"kind": "shove_prone", "applied": True})


def _topple(session: Session, c: Data, out: _Outcome) -> Data:
    dc = 8 + c["proficiency_bonus"] + c["ability_modifier"]
    saving = wa.save(session, c["target_id"], ("constitution",), dc)
    applied = saving["outcome"] == "FAILURE"
    if applied:
        wa.add_condition(out.defender, "prone")
    return {"kind": "topple", "applied": applied, "save": saving}


def _apply_mastery(session: Session, c: Data, out: _Outcome) -> None:
    actor, target, mastery, hit = c["actor_id"], c["target_id"], c["mastery"], out.hit
    if hit and mastery in {"sap", "slow", "vex"}:
        qualifies = mastery == "sap" or out.damage > 0
        if qualifies:
            wa.effect(session, mastery, actor, target)
        out.mastery_result = {"kind": mastery, "applied": qualifies}
    elif hit and mastery == "push":
        out.mastery_result = wa.push(
            session,
            actor,
            target,
            c["choice"].get("push_ft", 10),
        )
    elif hit and mastery == "topple":
        out.mastery_result = _topple(session, c, out)
    elif out.graze:
        out.mastery_result = {"kind": "graze", "applied": True}


def _remove_one_thrown(items: list[Any], thrown: Data | str) -> None:
    # A counted starting line ("10 Dart", "5 Hançer") is one record: a throw spends one of it, not the bundle.
    name = thrown.get("name") if isinstance(thrown, dict) else thrown
    counted = re.fullmatch(r"\s*(\d+)\s+(.+)", name) if isinstance(name, str) else None
    if counted and int(counted.group(1)) > 1:
        left = int(counted.group(1)) - 1
        rest = f"{left} {counted.group(2)}" if left > 1 else counted.group(2)
        if isinstance(thrown, dict):
            thrown["name"] = rest
        else:
            items[items.index(thrown)] = rest
    else:
        items.remove(thrown)


def _spend_thrown_weapon(session: Session, c: Data, out: _Outcome) -> None:
    actor, weapon, attacker = c["actor_id"], c["weapon"], out.attacker
    items = wa.inventory(session, actor, attacker)
    thrown = wa.item_for(session, actor, attacker, weapon, weapon["instance_id"])
    _remove_one_thrown(items, thrown)
    hands = wa.equipment(session, actor, attacker)
    for hand, value in hands.items():
        if value == weapon["instance_id"] or (
            (found := lookup(value)) and found["weapon_id"] == weapon["instance_id"]
        ):
            hands[hand] = None
    session.world_state.setdefault("spent_thrown_weapons", []).append(
        {
            "weapon_id": weapon["weapon_id"],
            "actor_id": actor,
            "target_id": c["target_id"],
        },
    )


def _spend_resources(session: Session, c: Data, out: _Outcome) -> None:
    actor, weapon = c["actor_id"], c["weapon"]
    if weapon.get("equipment_after") is not None:
        owner = session.world_state if actor == "player" else out.attacker
        owner["equipment"] = weapon["equipment_after"]
    if c["ammunition"]:
        owner = session.world_state if actor == "player" else out.attacker
        if actor == "player":
            item_use.ensure_ammunition(owner)
        owner["ammunition"][c["ammunition"]] -= 1
    if "thrown" in weapon["properties"] and c["mode"] != "melee":
        _spend_thrown_weapon(session, c, out)


def _spent_by_attack(e: Data, actor: str, target: str) -> bool:
    return bool(
        (e["kind"] == "sap" and e["target_id"] == actor)
        or (e["kind"] == monk_features.OPENING_EFFECT and e["target_id"] == target)
        or (e["kind"] == wa.GUIDING_EFFECT and e["target_id"] == target)
        or (
            e["kind"] == "vex"
            and e["source_actor"] == actor
            and e["target_id"] == target
        ),
    )


def _forget_used_effects(session: Session, c: Data) -> None:
    actor, target = c["actor_id"], c["target_id"]
    effects = session.world_state.get("attack_effects", [])
    effects[:] = [e for e in effects if not _spent_by_attack(e, actor, target)]


def _clear_spent_effects(session: Session, c: Data, out: _Outcome) -> None:
    if out.attacker.get("hidden") is True:
        out.attacker["hidden"] = False
        out.additional_effects.append({"kind": "hidden_location_revealed"})
    if not out.special:
        _forget_used_effects(session, c)
        # A newly granted Vex belongs to this hit, not the previous attack.
        if out.hit and c["mastery"] == "vex" and out.damage > 0:
            wa.effect(session, "vex", c["actor_id"], c["target_id"])
        if out.hit:
            out.additional_effects.extend(
                monk_features.after_hit(session, c, out.defender),
            )


def _count_attack(sequence: Data, c: Data, out: _Outcome) -> None:
    weapon = c["weapon"]
    sequence["attacks"] += 1
    if not out.special and "attack_rolls" in sequence:
        sequence["attack_rolls"] += 1
    if "light" in weapon["properties"] and c["origin"] in {"action", "continuation"}:
        sequence["light_weapon_ids"].append(weapon["instance_id"])
    if c["origin"] in {"light", "nick"}:
        sequence["light_used"] = True
    if "loading" in weapon["properties"]:
        sequence["loading_origins"].append(c["loading_key"])
    if c["origin"] == "action":
        sequence["active_action_key"] = c["loading_key"]
        sequence["action_index"] = sequence.get("action_index", 0) + 1


def _record_sequence(session: Session, c: Data, out: _Outcome) -> None:
    actor = c["actor_id"]
    if not session.world_state["combat"]["active"]:
        return
    sequence = wa.turn_state(session, actor)
    if actor == "player":
        paladin_features.observe_attack(
            session,
            weapon=c["weapon"],
            target=c["target_id"],
            landed=out.hit and not out.special,
            critical=out.critical,
        )
    _count_attack(sequence, c, out)


def _attack_header(c: Data, out: _Outcome, combat: Data) -> Data:
    actor, target, weapon = c["actor_id"], c["target_id"], c["weapon"]
    return {
        "action": "attack" if actor == "player" else "enemy_attack",
        "status": "resolved",
        "success": out.hit,
        "outcome": "critical_hit" if out.critical else "hit" if out.hit else "miss",
        "actor_id": actor,
        "actor": actor,
        "actor_name": out.attacker.get("name"),
        "target_id": target,
        "target": target,
        "target_name": out.defender.get("name"),
        "combat_id": combat.get("combat_id"),
        "weapon": "Kılıç" if weapon["weapon_id"] == "longsword" else weapon["name"],
        "weapon_id": weapon["weapon_id"],
        "attack_type": c["mode"],
        "attack_origin": c["origin"],
        "ability_used": c["ability"],
        "ability_modifier": c["ability_modifier"],
        "proficient": c["proficient"],
        "proficiency_bonus": c["proficiency_bonus"],
        "proficiency_applied": c["proficient"],
        "attack_bonuses": c["attack_modifiers"],
        "damage_modifiers": c["damage_modifiers"],
        "attack_bonus": c["attack_bonus"],
    }


def _attack_roll_fields(c: Data, out: _Outcome) -> Data:
    resolution = out.resolution
    rolled = cast(Data, resolution or out.unarmed_save)
    return {
        "attack_roll": resolution["selected_roll"] if resolution else None,
        "attack_rolls": resolution["raw_rolls"] if resolution else [],
        "attack_total": resolution["total"] if resolution else None,
        "resolution": rolled,
        "unarmed_option": c["unarmed_option"] if c["unarmed"] else None,
        "action_id": rolled.get("action_id"),
        "resolution_id": rolled.get("resolution_id"),
        "attack_id": rolled.get("resolution_id"),
        "advantage_sources": c["advantage_sources"],
        "disadvantage_sources": c["disadvantage_sources"],
        "disadvantage": bool(c["disadvantage_sources"]) and not c["advantage_sources"],
        "cover_state": c["cover"],
        "target_ac_base": c["target_ac_base"],
        "target_ac": c["target_ac"],
        "natural_20": bool(resolution and resolution["selected_roll"] == 20),
        "natural_1": bool(resolution and resolution["selected_roll"] == 1),
    }


def _attack_damage_fields(session: Session, c: Data, out: _Outcome) -> Data:
    target, weapon, defender, mastery_result = (
        c["target_id"],
        c["weapon"],
        out.defender,
        out.mastery_result,
    )
    return {
        "critical": out.critical,
        "hit": out.hit,
        "damage": out.damage,
        "damage_type": weapon["damage_type"],
        "raw_damage": sum(out.raw_grouped.values()),
        "damage_rolls": out.damage_rolls,
        "damage_instances": out.damage_instances,
        "mastery": c["mastery"],
        "mastery_effect": mastery_result,
        "additional_effects": out.additional_effects,
        "ammunition_consumed": {"type": c["ammunition"], "quantity": 1}
        if c["ammunition"]
        else None,
        "weapon_instance_id": weapon.get("instance_id"),
        "target_hp_before": out.hp_before,
        "target_hp_after": out.hp_after,
        "target_status": session.world_state.get("player_combat_status", "active")
        if target == "player"
        else defender.get("combat_status", "active"),
        "resulting_conditions": sorted(wa.conditions(session, target, defender)),
        "resulting_position": mastery_result
        if mastery_result and mastery_result["kind"] == "push"
        else None,
        "species_effects": out.species_effects,
        **{k: v for k, v in out.hp_result.items() if k != "species_effects"},
    }


def _attack_result(session: Session, c: Data, out: _Outcome) -> Data:
    header = _attack_header(c, out, session.world_state["combat"])
    return {
        **header,
        **_attack_roll_fields(c, out),
        **_attack_damage_fields(session, c, out),
    }


def _finish_attack(session: Session, c: Data, result: Data, out: _Outcome) -> None:
    rogue_features.after_attack(session, c, result, out.sneak)
    for event in ("after_attack", "after_damage", "after_mastery"):
        # Notifications, not unvalidated mutation commands.
        wa.hook(session, event, result)
    import monster_combat

    monster_combat.observe_attack(session, result)
    if out.hit and c["choice"].get("cleave_target_id"):
        wa.turn_state(session, c["actor_id"])["cleave_used"] = True
        second_choice = {
            k: v
            for k, v in c["choice"].items()
            if k not in {"cleave_target_id", "reckless_attack", "sacred_weapon"}
        }
        result["cleave_attack"] = wa.resolve(
            session,
            c["actor_id"],
            c["choice"]["cleave_target_id"],
            c["weapon"]["weapon_id"],
            second_choice,
            origin="cleave",
        )
    history = session.world_state.setdefault("attack_results", [])
    history.append(copy.deepcopy(result))
    del history[:-32]


def _roll_to_hit(session: Session, c: Data, out: _Outcome) -> None:
    actor = c["actor_id"]
    if actor == "player" and c["choice"].get("sacred_weapon"):
        paladin_features.begin_sacred_weapon(session, c["weapon"])
    if out.special:
        _roll_unarmed_save(session, c, out)
    else:
        _roll_attack(session, c, out)
    # Observe the actual roll/save, including misses, before damage can close combat.
    if actor == "player":
        barbarian_rage.observe_enemy_roll_or_save(session, c["target_id"])
    out.graze = not out.hit and not c["auto_miss"] and c["mastery"] == "graze"


def _collect_damage(session: Session, c: Data, out: _Outcome) -> None:
    if out.hit and not out.special:
        _roll_hit_damage(session, c, out)
    elif out.graze:
        out.components.append(
            {
                "damage_type": c["weapon"]["damage_type"],
                "raw_damage": max(0, c["ability_modifier"]),
            },
        )
    _group_damage(out)
    if c["target_id"] == "player":
        _reduce_for_player(session, c, out)


def _resolve(session, c):
    attacker, defender = (
        wa.actor_data(session, c["actor_id"]),
        wa.actor_data(session, c["target_id"]),
    )
    out = _Outcome(
        attacker,
        defender,
        defender["current_hp"],
        c["unarmed"] and c["unarmed_option"] != "damage",
    )
    _roll_to_hit(session, c, out)
    _collect_damage(session, c, out)
    _mitigate_groups(session, c, out)
    _damage_target(session, c, out)
    if out.special and out.hit:
        _apply_unarmed_option(session, c, out)
    _apply_mastery(session, c, out)
    _spend_resources(session, c, out)
    _clear_spent_effects(session, c, out)
    _record_sequence(session, c, out)
    result = _attack_result(session, c, out)
    _finish_attack(session, c, result, out)
    return result


import weapon_attack as wa  # noqa: E402 - last, so this half imports first too (weapon_attack reads _resolve from here)
