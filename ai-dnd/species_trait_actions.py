"""Species trait actions, rests and the class features the species panel also carries.

Split out of game_parts/combat_flow.resolve_species_trait_action (G4.2 batch C): one handler per action, the same
checks, writes and messages in the same order. Engine names are read as game.<name> so a patch on game still reaches them.
"""
from dataclasses import dataclass
from typing import Any

import action_economy
import campaign_time
import effect_targeting
import game
import weapon_attack


def _session() -> Any:
    """The engine session; typed Any because game._session() reads as Optional to the type checker."""
    return game._session()


@dataclass
class _Request:
    action: Any
    form: Any
    ancestry: Any
    armed: Any
    elapsed_seconds: Any
    healing_amount: Any
    remove_poisoned: Any
    draconic_ancestry: Any
    shape: Any
    target_id: Any
    character: Any
    species: Any
    state: Any
    combat: Any


def _require_species(req, expected):
    if req.species not in expected:
        raise ValueError("Bu tür yeteneği karakterin için kullanılamaz.")


def _require_action_turn(req):
    if req.combat["active"]:
        action_economy.validate_actor(_session())


def _rest_precheck(action, elapsed_seconds):
    """Every refusal a rest can give before the clock moves; returns the shortest allowed rest in seconds."""
    if "campaign_time" not in _session().world_state:
        raise ValueError("Dinlenmeden önce başlangıç sahnesi belirlenmeli.")
    minimum = 3600 if action == "short_rest" else 8 * 3600
    if elapsed_seconds is not None and (
        type(elapsed_seconds) is not int or not minimum <= elapsed_seconds <= campaign_time.DAY * 365
    ):
        raise ValueError("Dinlenme süresi geçersiz.")
    if game.ensure_combat_state()["active"]:
        raise ValueError("Çatışma sırasında dinlenemezsin.")
    if action == "long_rest" and game.long_rest_gap_seconds(_session().world_state):
        raise ValueError("Yeni uzun dinlenmeye başlamadan önce son tamamlanmadan 16 oyun saati geçmeli.")
    return minimum


def _interrupted_rest_result(action, rest_time):
    """The result of a rest the clock cut short; an hour of a long rest still gives the Short Rest hit dice and rage."""
    import barbarian_rage
    import character_progression
    interrupted_effects = {"time_result": rest_time, "rest_completed": False}
    if action == "long_rest" and rest_time.get("elapsed_seconds", 0) >= 3600:
        # PHB 2024 Long Rest (PDF 370): rested at least 1 hour before the interruption -> the benefits of a Short Rest.
        # Only the Hit Point Dice window is given here; species Short Rest features are not (HANDOFF).
        import hit_dice
        interrupted_effects["short_rest_hit_dice"] = True  # only the Hit Dice part of the Short Rest benefits
        interrupted_effects["hit_dice"] = hit_dice.open_window(_session())
        # Rage has its own source-backed Short Rest recovery. An
        # interrupted Long Rest after an hour grants one, not all uses.
        barbarian_rage.restore(_session(), "short_rest")
        character_progression.rest_recovery(_session(), "short_rest")
    return {
        "action": action, "message": "Dinlenme tamamlanmadı; önce karşılaşma için karar vermelisin.",
        "effects": interrupted_effects,
    }


def _rest_prelude(action, elapsed_seconds):
    """Checks and clock advance both rests share. Returns (rest_time, early_result); early_result is None for a finished rest."""
    import barbarian_rage
    import character_progression
    barbarian_rage.prepare_restore(_session())
    character_progression.prepare_rest(_session())
    if action == "long_rest":
        import sorcery_points
        sorcery_points.prepare_restore(_session())
    game.ensure_campaign_clock()
    minimum = _rest_precheck(action, elapsed_seconds)
    rest_time = game.advance_campaign_time(elapsed_seconds if elapsed_seconds is not None else minimum, action)
    if rest_time.get("condition_death"):
        # D-145: the one result shape every rest answers with, so the panel's contract keeps the death too.
        return rest_time, {"action": action, "message": "Dinlenme, mevcut ölüm politikasınca kesildi.",
                           "effects": {"time_result": rest_time, "rest_completed": False}}
    if rest_time.get("interrupted"):
        return rest_time, _interrupted_rest_result(action, rest_time)
    return rest_time, None


def _choose_giant_ancestry(req):
    _require_species(req, {"Goliath"})
    if req.combat["active"]:
        raise ValueError("Dev Atası çatışma sırasında seçilemez.")
    if req.ancestry not in game.GIANT_ANCESTRY_IDS:
        raise ValueError("Geçerli bir Dev Atası seç.")
    if req.character.get("giant_ancestry") is not None:
        raise ValueError("Dev Atası zaten seçilmiş; kampanya içinde değiştirilemez.")
    req.character["giant_ancestry"] = req.ancestry
    req.state["giant_ancestry_uses_remaining"] = req.character.get("proficiency_bonus", 2)
    return "Dev Atası seçimi kaydedildi.", {"giant_ancestry": req.ancestry}


def _healing_hands(req):
    character, state, combat = req.character, req.state, req.combat
    _require_species(req, {"Aasimar"})
    _require_action_turn(req)
    if combat["active"]:
        action_economy.action_slot(_session(), "player", "feature")
    if state["healing_hands_uses_remaining"] <= 0:
        raise ValueError("Şifa Veren Eller uzun dinlenmeye kadar kullanıldı.")
    if character["current_hp"] >= character["max_hp"]:
        raise ValueError("Can puanın zaten en yüksek düzeyde.")
    rolls = [
        _session().rng.randint(1, 4)
        for _ in range(character.get("proficiency_bonus", 2))
    ]
    healing = min(sum(rolls), character["max_hp"] - character["current_hp"])
    game.heal_player(healing)
    state["healing_hands_uses_remaining"] -= 1
    effects = {"dice": rolls, "healing": healing, "heal_source": "species", "current_hp": character["current_hp"]}
    message = f"Şifa Veren Eller {healing} can puanı yeniledi."
    if combat["active"]:
        game._mark_combat_action_used("player", "feature")
        effects["turn_end"] = [] if action_economy.holding(_session()) else game._finish_species_player_turn()
        if not action_economy.holding(_session()) and not game._combat_end_if_decided():
            advanced, _, _ = game.advance_combat_turn()
            if advanced:
                effects["enemy_actions"] = game._resolve_enemy_turns_until_player()
    return message, effects


def _necrotic_shroud_saves(req):
    character, state = req.character, req.state
    save_dc = 8 + character.get("proficiency_bonus", 2) + character.get("charisma_mod", 0)
    saves = []
    reachable = effect_targeting.eligible_effect_targets(_session(), "player", game.NECROTIC_SHROUD_SPEC)
    for npc in _session().world_state.get("npcs", []):
        if not isinstance(npc, dict) or npc.get("id") not in reachable:
            continue
        save_bonus = npc.get("charisma_save_bonus", npc.get("charisma_modifier", 0))
        if type(save_bonus) is not int:
            save_bonus = 0
        resolution = game.resolve_saving_throw(
            roll_fn=game.roll_d20,
            ability="charisma",
            dc=save_dc,
            ability_modifier=save_bonus,
        )
        save_roll = resolution["selected_roll"]
        frightened = resolution["outcome"] == "FAILURE"
        if frightened:
            npc["frightened_until_player_turn"] = state["player_turn_counter"] + 2
        saves.append(
            {
                "target_id": npc.get("id"),
                "save_roll": save_roll,
                "save_bonus": save_bonus,
                "save_dc": save_dc,
                "frightened": frightened,
                "resolution": resolution,
            }
        )
    return saves


def _celestial_revelation(req):
    character, state, form = req.character, req.state, req.form
    _require_species(req, {"Aasimar"})
    _require_action_turn(req)
    if character.get("level", 1) < 3:
        raise ValueError("Göksel Tecelli 3. seviyede açılır.")
    if form not in game.CELESTIAL_REVELATION_FORMS:
        raise ValueError("Geçerli bir Göksel Tecelli biçimi seç.")
    if state["celestial_revelation_uses_remaining"] <= 0:
        raise ValueError("Göksel Tecelli uzun dinlenmeye kadar kullanıldı.")
    if state["active_celestial_form"] is not None:
        raise ValueError("Başka bir Göksel Tecelli biçimi zaten etkin.")
    game._species_bonus_action()
    state["celestial_revelation_uses_remaining"] -= 1
    state["active_celestial_form"] = form
    state["celestial_revelation_turns_remaining"] = 10
    game.effect_lifecycle.start_effect(state, "celestial_revelation")
    effects = {}
    if form == "heavenly_wings":
        state["movement_effect"] = {
            "kind": "flight",
            "speed_ft": character.get("speed_ft", 30),
        }
    elif form == "necrotic_shroud":
        effects["saves"] = _necrotic_shroud_saves(req)
    effects.update({"form": form, "duration_turns": 10})
    return "Göksel Tecelli etkinleştirildi.", effects


def _large_form(req):
    character, state = req.character, req.state
    _require_species(req, {"Goliath"})
    _require_action_turn(req)
    if character.get("level", 1) < 5:
        raise ValueError("Büyük Biçim 5. seviyede açılır.")
    if state["large_form_uses_remaining"] <= 0:
        raise ValueError("Büyük Biçim uzun dinlenmeye kadar kullanıldı.")
    if state["large_form_turns_remaining"] > 0:
        raise ValueError("Büyük Biçim zaten etkin.")
    game._species_bonus_action()
    state["large_form_uses_remaining"] -= 1
    state["large_form_turns_remaining"] = 100
    game.effect_lifecycle.start_effect(state, "large_form")
    if req.combat["active"]:
        resources = action_economy.ensure(_session())["player"]
        resources["movement_available"] = max(
            resources["movement_used"], action_economy.movement_limit(_session(), "player"))
    state["movement_effect"] = {
        "kind": "large_form",
        "size": "Large",
        "speed_bonus_ft": 10,
    }
    effects = {
        "size": "Large",
        "speed_ft": character.get("speed_ft", 35) + 10,
        "strength_checks_advantage": True,
        "duration_turns": 100,
        "duration_minutes": 10,
    }
    return "Büyük Biçim etkinleştirildi.", effects


def _adrenaline_rush(req):
    character, state = req.character, req.state
    _require_species(req, {"Orc"})
    _require_action_turn(req)
    if state["adrenaline_rush_uses_remaining"] <= 0:
        raise ValueError("Adrenalin Patlaması için kullanım kalmadı.")
    game._species_bonus_action()
    state["adrenaline_rush_uses_remaining"] -= 1
    granted_hp = character.get("proficiency_bonus", 2)
    game.grant_temporary_hit_points(granted_hp)
    speed = character.get("speed_ft", 30) + (
        10 if state["large_form_turns_remaining"] > 0 else 0
    )
    state["movement_budget_ft"] = speed * 2
    state["movement_effect"] = {"kind": "dash", "distance_ft": speed * 2}
    if req.combat["active"]:
        resources = action_economy.ensure(_session())["player"]
        resources["dash_count"] = resources.get("dash_count", 0) + 1
        resources["movement_available"] = max(
            resources["movement_used"], action_economy.movement_limit(_session(), "player"))
    effects = {
        "temporary_hit_points": state["temporary_hit_points"],
        "dash_distance_ft": speed * 2,
    }
    return "Adrenalin Patlaması kullanıldı; Dash hareketi ve geçici can kazanıldı.", effects


def _cloud_jaunt(req):
    state = req.state
    _require_species(req, {"Goliath"})
    _require_action_turn(req)
    if req.character.get("giant_ancestry") != "cloud":
        raise ValueError("Bulut Devi kökeni seçili değil.")
    if state["giant_ancestry_uses_remaining"] <= 0:
        raise ValueError("Dev Atası kullanımı kalmadı.")
    game._species_bonus_action()
    state["giant_ancestry_uses_remaining"] -= 1
    state["movement_effect"] = {"kind": "teleport", "distance_ft": 30}
    import bounded_encounter
    bounded_encounter.unlocated_move(_session(), "player")
    effects = {
        "teleport_distance_ft": 30,
        "ancestry_uses_remaining": state["giant_ancestry_uses_remaining"],
    }
    return "Bulut Devi Işınlanmasıyla 30 fitlik ışınlanma kullanıldı.", effects


def _arm_giant_ancestry(req):
    character, state, armed = req.character, req.state, req.armed
    _require_species(req, {"Goliath"})
    if armed is not None and type(armed) is not bool:
        raise ValueError("Dev Atası hazır durumu geçersiz.")
    if character.get("giant_ancestry") not in {"fire", "frost", "hill", "stone", "storm"}:
        raise ValueError("Bu Dev Atası saldırı veya hasar tepkisiyle etkinleştirilmiyor.")
    if state["giant_ancestry_uses_remaining"] <= 0:
        raise ValueError("Dev Atası kullanımı kalmadı.")
    state["giant_ancestry_armed"] = (
        not state["giant_ancestry_armed"] if armed is None else armed
    )
    message = (
        "Dev Atası etkisi sonraki uygun durumda kullanılacak."
        if state["giant_ancestry_armed"]
        else "Dev Atası etkisi hazır beklemeden çıkarıldı."
    )
    effects = {
        "armed": state["giant_ancestry_armed"],
        "ancestry": character["giant_ancestry"],
        "uses_remaining": state["giant_ancestry_uses_remaining"],
    }
    return message, effects


def _choose_draconic_ancestry(req):
    import dragonborn_breath
    return dragonborn_breath.choose_ancestry(_session(), req.draconic_ancestry)


def _breath_weapon(req):
    import dragonborn_breath
    return dragonborn_breath.breathe(_session(), req.shape, req.target_id)


def _short_rest(req):
    character, state, species, elapsed_seconds = req.character, req.state, req.species, req.elapsed_seconds
    if req.combat["active"]:
        raise ValueError("Çatışma sırasında dinlenemezsin.")
    if elapsed_seconds is not None and (type(elapsed_seconds) is not int or elapsed_seconds < 3600):
        raise ValueError("Kısa dinlenme en az bir saat sürer.")
    refreshed = 0
    if species == "Orc":
        maximum = character.get("proficiency_bonus", 2)
        refreshed = max(0, maximum - state["adrenaline_rush_uses_remaining"])
        state["adrenaline_rush_uses_remaining"] = maximum
    state["movement_budget_ft"] = 0
    state["movement_effect"] = None
    effects: dict[str, Any] = {"adrenaline_rush_uses_refreshed": refreshed}
    import barbarian_rage
    import character_progression
    import hit_dice
    effects["hit_dice"] = hit_dice.open_window(_session())  # K07: the player spends dice one request at a time
    barbarian_rage.restore(_session(), "short_rest")
    character_progression.rest_recovery(_session(), "short_rest")
    message = (
        "Kısa dinlenme tamamlandı; Adrenalin Patlaması kullanımları yenilendi."
        if species == "Orc"
        else "Kısa dinlenme tamamlandı; bu türün kısa dinlenmeyle yenilenen yeteneği yok."
    )
    return message, effects


def _long_rest_refreshed(character, species, old_state):
    """What this Long Rest gives back per species trait, read before the trait state is rebuilt."""
    proficiency_bonus = character.get("proficiency_bonus", 2)
    return {
        "healing_hands": max(0, (1 if species == "Aasimar" else 0) - old_state["healing_hands_uses_remaining"]),
        "celestial_revelation": max(0, (1 if species == "Aasimar" else 0) - old_state["celestial_revelation_uses_remaining"]),
        "giant_ancestry": max(0, (proficiency_bonus if species == "Goliath" else 0) - old_state["giant_ancestry_uses_remaining"]),
        "large_form": max(0, (1 if species == "Goliath" else 0) - old_state["large_form_uses_remaining"]),
        "adrenaline_rush": max(0, (proficiency_bonus if species == "Orc" else 0) - old_state["adrenaline_rush_uses_remaining"]),
        "relentless_endurance": not old_state["relentless_endurance_available"] and species in {"Orc", "Half-Orc"},
    }


def _long_rest(req):
    character, species, elapsed_seconds = req.character, req.species, req.elapsed_seconds
    if req.combat["active"]:
        raise ValueError("Çatışma sırasında dinlenemezsin.")
    if elapsed_seconds is not None and (type(elapsed_seconds) is not int or elapsed_seconds < 8 * 3600):
        raise ValueError("Uzun dinlenme en az sekiz saat sürer.")
    old_state = req.state
    if (not _session().world_state.get("supplies_policy", {}).get("enabled", False)
            or not _session().world_state.get("supplies_accounting", {}).get("missing")):
        character["exhaustion"] = max(0, weapon_attack.exhaustion(character) - 1)
    refreshed = _long_rest_refreshed(character, species, old_state)
    long_rest_healing = game.heal_player(character["max_hp"] - character["current_hp"])
    import hit_dice
    hit_dice.restore_all(character)  # PHB 2024 Long Rest: ALL spent Hit Point Dice return
    import dragonborn_breath
    dragonborn_breath.long_rest(character)  # Breath Weapon: every use returns (D-233)
    _session().world_state["player_combat_status"] = "active"
    character["species_trait_state"] = game._new_persisted_species_trait_state(
        species, character.get("proficiency_bonus", 2)
    )
    character.pop("temporary_hit_points", None)
    for npc in _session().world_state.get("npcs", []):
        if isinstance(npc, dict):
            npc.pop("frightened_until_player_turn", None)
            npc.pop("speed_penalty_ft", None)
            npc.pop("speed_penalty_turns_remaining", None)
            npc.pop("prone", None)
    effects = {"refreshed": refreshed, "current_hp": character["current_hp"],
               "healing": long_rest_healing, "heal_source": "rest"}
    import spell_scope
    spell_scope.restore_slots(_session())
    import spell_preparation
    spell_preparation.open_window(_session(), "long_rest")  # 4C.2: Wizard/Cleric choose again after a finished Long Rest
    import sorcery_points
    sorcery_points.restore(_session())
    import barbarian_rage
    barbarian_rage.restore(_session(), "long_rest")
    import character_progression
    character_progression.rest_recovery(_session(), "long_rest")
    _session().world_state["last_long_rest_completed_at"] = _session().world_state["campaign_time"]["elapsed_seconds"]
    return "Gözlerini kapatıyorsun; uyandığında yorgunluğun gitmiş, gücün yerine gelmiş.", effects


def _spend_hit_die(req):
    import hit_dice
    if req.combat["active"]:
        raise ValueError("Çatışma sırasında Hit Point Dice harcanamaz.")
    effects = hit_dice.spend(_session(), game.heal_player)
    return f"Bir Hit Point Die harcandı; {effects['healing']} can puanı yenilendi.", effects


def _second_wind(req):
    import fighter_features
    effects = fighter_features.second_wind_outside_combat(_session())
    return f"Second Wind kullanıldı; {effects['healing']} can puanı yenilendi.", effects


def _lay_on_hands(req):
    import paladin_features
    effects = paladin_features.lay_on_hands_outside_combat(_session(), req.healing_amount, req.remove_poisoned)
    return f"Lay On Hands kullanıldı; {effects['healing']} can puanı yenilendi, havuzda {effects['pool_remaining']} kaldı.", effects


def _divine_sense(req):
    import paladin_features
    effects = paladin_features.divine_sense_outside_combat(_session())
    return f"Divine Sense açıldı; kalan Channel Divinity: {effects['uses_remaining']}.", effects


_HANDLERS = {
    "choose_giant_ancestry": _choose_giant_ancestry,
    "healing_hands": _healing_hands,
    "celestial_revelation": _celestial_revelation,
    "large_form": _large_form,
    "adrenaline_rush": _adrenaline_rush,
    "cloud_jaunt": _cloud_jaunt,
    "arm_giant_ancestry": _arm_giant_ancestry,
    "choose_draconic_ancestry": _choose_draconic_ancestry,
    "breath_weapon": _breath_weapon,
    "short_rest": _short_rest,
    "long_rest": _long_rest,
    "spend_hit_die": _spend_hit_die,
    "second_wind": _second_wind,
    "lay_on_hands": _lay_on_hands,
    "divine_sense": _divine_sense,
}


def resolve(action, form=None, ancestry=None, armed=None, elapsed_seconds=None, *, healing_amount=None, remove_poisoned=None,
            draconic_ancestry=None, shape=None, target_id=None):
    game.require_player_can_act()
    rest_time: Any = None  # set by the rest prelude; the closing rest block reads it for the same two actions
    if action in {"short_rest", "long_rest"}:
        rest_time, early_result = _rest_prelude(action, elapsed_seconds)
        if early_result is not None:
            return early_result
    character = _session().character
    species = character.get("species", character.get("race"))
    state = game._species_trait_state()
    combat = game.ensure_combat_state()
    handler = _HANDLERS.get(action)
    if handler is None:
        raise ValueError("Bilinmeyen tür yeteneği.")
    request = _Request(action, form, ancestry, armed, elapsed_seconds, healing_amount, remove_poisoned,
                       draconic_ancestry, shape, target_id, character, species, state, combat)
    message, effects = handler(request)
    if action in {"short_rest", "long_rest"}:
        game.ensure_campaign_clock()
        if "campaign_time" not in _session().world_state:
            raise ValueError("Dinlenmeden önce başlangıç sahnesi belirlenmeli.")
        effects["time_result"] = rest_time
    return {"action": action, "message": message, "effects": effects}
