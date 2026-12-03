"""G4.2 batch C: pin the exact results of game_parts/combat_flow.resolve_species_trait_action before it is split.

Engine fixtures only (no campaign is started): test_species_traits.make_session, seed 17.
"""
from __future__ import annotations

import json
import unittest

from unittest.mock import patch

from api.tests.test_species_traits import attack_fixture, make_session


EXPECTED = json.loads(r'''
{
 "arm": {
  "action": "arm_giant_ancestry",
  "effects": {
   "ancestry": "fire",
   "armed": true,
   "uses_remaining": 2
  },
  "message": "Dev Atası etkisi sonraki uygun durumda kullanılacak."
 },
 "arm_bad": {
  "error": "Bu Dev Atası saldırı veya hasar tepkisiyle etkinleştirilmiyor."
 },
 "arm_badtype": {
  "error": "Dev Atası hazır durumu geçersiz."
 },
 "choose_again": {
  "error": "Dev Atası zaten seçilmiş; kampanya içinde değiştirilemez."
 },
 "choose_bad": {
  "error": "Geçerli bir Dev Atası seç."
 },
 "choose_ok": {
  "action": "choose_giant_ancestry",
  "effects": {
   "giant_ancestry": "cloud"
  },
  "message": "Dev Atası seçimi kaydedildi."
 },
 "choose_state": [
  "cloud",
  2
 ],
 "choose_wrong_species": {
  "error": "Bu tür yeteneği karakterin için kullanılamaz."
 },
 "combat_Aasimar_healing_hands": {
  "action": "healing_hands",
  "effects": {
   "current_hp": 15,
   "dice": [
    4,
    3
   ],
   "enemy_actions": "1 item(s)",
   "heal_source": "species",
   "healing": 7,
   "turn_end": "0 item(s)"
  },
  "message": "Şifa Veren Eller 7 can puanı yeniledi."
 },
 "combat_Aasimar_healing_hands_state": [
  {
   "active_celestial_form": null,
   "adrenaline_rush_uses_remaining": 0,
   "bonus_action_used_round": null,
   "celestial_damage_used_turn": null,
   "celestial_revelation_turns_remaining": 0,
   "celestial_revelation_uses_remaining": 1,
   "giant_ancestry_armed": false,
   "giant_ancestry_uses_remaining": 0,
   "healing_hands_uses_remaining": 0,
   "large_form_turns_remaining": 0,
   "large_form_uses_remaining": 0,
   "movement_budget_ft": 0,
   "movement_effect": null,
   "player_turn_counter": 1,
   "relentless_endurance_available": false,
   "temporary_hit_points": 0
  },
  4
 ],
 "combat_Aasimar_short_rest": {
  "error": "Çatışma sırasında dinlenemezsin."
 },
 "combat_Aasimar_short_rest_state": [
  {
   "active_celestial_form": null,
   "adrenaline_rush_uses_remaining": 0,
   "bonus_action_used_round": null,
   "celestial_damage_used_turn": null,
   "celestial_revelation_turns_remaining": 0,
   "celestial_revelation_uses_remaining": 1,
   "giant_ancestry_armed": false,
   "giant_ancestry_uses_remaining": 0,
   "healing_hands_uses_remaining": 0,
   "large_form_turns_remaining": 0,
   "large_form_uses_remaining": 0,
   "movement_budget_ft": 0,
   "movement_effect": null,
   "player_turn_counter": 1,
   "relentless_endurance_available": false,
   "temporary_hit_points": 0
  },
  4
 ],
 "combat_Goliath_choose_giant_ancestry": {
  "error": "Dev Atası çatışma sırasında seçilemez."
 },
 "combat_Goliath_choose_giant_ancestry_state": [
  {
   "active_celestial_form": null,
   "adrenaline_rush_uses_remaining": 0,
   "bonus_action_used_round": null,
   "celestial_damage_used_turn": null,
   "celestial_revelation_turns_remaining": 0,
   "celestial_revelation_uses_remaining": 0,
   "giant_ancestry_armed": false,
   "giant_ancestry_uses_remaining": 2,
   "healing_hands_uses_remaining": 0,
   "large_form_turns_remaining": 0,
   "large_form_uses_remaining": 1,
   "movement_budget_ft": 0,
   "movement_effect": null,
   "player_turn_counter": 0,
   "relentless_endurance_available": false,
   "temporary_hit_points": 0
  },
  8
 ],
 "combat_Goliath_cloud_jaunt": {
  "action": "cloud_jaunt",
  "effects": {
   "ancestry_uses_remaining": 1,
   "teleport_distance_ft": 30
  },
  "message": "Bulut Devi Işınlanmasıyla 30 fitlik ışınlanma kullanıldı."
 },
 "combat_Goliath_cloud_jaunt_state": [
  {
   "active_celestial_form": null,
   "adrenaline_rush_uses_remaining": 0,
   "bonus_action_used_round": 1,
   "celestial_damage_used_turn": null,
   "celestial_revelation_turns_remaining": 0,
   "celestial_revelation_uses_remaining": 0,
   "giant_ancestry_armed": false,
   "giant_ancestry_uses_remaining": 1,
   "healing_hands_uses_remaining": 0,
   "large_form_turns_remaining": 0,
   "large_form_uses_remaining": 1,
   "movement_budget_ft": 0,
   "movement_effect": {
    "distance_ft": 30,
    "kind": "teleport"
   },
   "player_turn_counter": 0,
   "relentless_endurance_available": false,
   "temporary_hit_points": 0
  },
  8
 ],
 "combat_Goliath_large_form": {
  "action": "large_form",
  "effects": {
   "duration_minutes": 10,
   "duration_turns": 100,
   "size": "Large",
   "speed_ft": 45,
   "strength_checks_advantage": true
  },
  "message": "Büyük Biçim etkinleştirildi."
 },
 "combat_Goliath_large_form_state": [
  {
   "active_celestial_form": null,
   "adrenaline_rush_uses_remaining": 0,
   "bonus_action_used_round": 1,
   "celestial_damage_used_turn": null,
   "celestial_revelation_turns_remaining": 0,
   "celestial_revelation_uses_remaining": 0,
   "effect_clock": {
    "last_event": {},
    "remaining_s": {
     "large_form": 600
    },
    "version": 1
   },
   "giant_ancestry_armed": false,
   "giant_ancestry_uses_remaining": 2,
   "healing_hands_uses_remaining": 0,
   "large_form_turns_remaining": 100,
   "large_form_uses_remaining": 0,
   "movement_budget_ft": 0,
   "movement_effect": {
    "kind": "large_form",
    "size": "Large",
    "speed_bonus_ft": 10
   },
   "player_turn_counter": 0,
   "relentless_endurance_available": false,
   "temporary_hit_points": 0
  },
  8
 ],
 "combat_Orc_adrenaline_rush": {
  "action": "adrenaline_rush",
  "effects": {
   "dash_distance_ft": 60,
   "temporary_hit_points": 2
  },
  "message": "Adrenalin Patlaması kullanıldı; Dash hareketi ve geçici can kazanıldı."
 },
 "combat_Orc_adrenaline_rush_state": [
  {
   "active_celestial_form": null,
   "adrenaline_rush_uses_remaining": 1,
   "bonus_action_used_round": 1,
   "celestial_damage_used_turn": null,
   "celestial_revelation_turns_remaining": 0,
   "celestial_revelation_uses_remaining": 0,
   "giant_ancestry_armed": false,
   "giant_ancestry_uses_remaining": 0,
   "healing_hands_uses_remaining": 0,
   "large_form_turns_remaining": 0,
   "large_form_uses_remaining": 0,
   "movement_budget_ft": 60,
   "movement_effect": {
    "distance_ft": 60,
    "kind": "dash"
   },
   "player_turn_counter": 0,
   "relentless_endurance_available": true,
   "temporary_hit_points": 2
  },
  8
 ],
 "combat_Orc_long_rest": {
  "error": "Çatışma sırasında dinlenemezsin."
 },
 "combat_Orc_long_rest_state": [
  {
   "active_celestial_form": null,
   "adrenaline_rush_uses_remaining": 1,
   "bonus_action_used_round": 1,
   "celestial_damage_used_turn": null,
   "celestial_revelation_turns_remaining": 0,
   "celestial_revelation_uses_remaining": 0,
   "giant_ancestry_armed": false,
   "giant_ancestry_uses_remaining": 0,
   "healing_hands_uses_remaining": 0,
   "large_form_turns_remaining": 0,
   "large_form_uses_remaining": 0,
   "movement_budget_ft": 60,
   "movement_effect": {
    "distance_ft": 60,
    "kind": "dash"
   },
   "player_turn_counter": 0,
   "relentless_endurance_available": true,
   "temporary_hit_points": 2
  },
  8
 ],
 "combat_Orc_spend_hit_die": {
  "error": "Çatışma sırasında Hit Point Dice harcanamaz."
 },
 "combat_Orc_spend_hit_die_state": [
  {
   "active_celestial_form": null,
   "adrenaline_rush_uses_remaining": 1,
   "bonus_action_used_round": 1,
   "celestial_damage_used_turn": null,
   "celestial_revelation_turns_remaining": 0,
   "celestial_revelation_uses_remaining": 0,
   "giant_ancestry_armed": false,
   "giant_ancestry_uses_remaining": 0,
   "healing_hands_uses_remaining": 0,
   "large_form_turns_remaining": 0,
   "large_form_uses_remaining": 0,
   "movement_budget_ft": 60,
   "movement_effect": {
    "distance_ft": 60,
    "kind": "dash"
   },
   "player_turn_counter": 0,
   "relentless_endurance_available": true,
   "temporary_hit_points": 2
  },
  8
 ],
 "hands": {
  "action": "healing_hands",
  "effects": {
   "current_hp": 15,
   "dice": [
    4,
    3
   ],
   "heal_source": "species",
   "healing": 7
  },
  "message": "Şifa Veren Eller 7 can puanı yeniledi."
 },
 "hands_again": {
  "error": "Şifa Veren Eller uzun dinlenmeye kadar kullanıldı."
 },
 "hands_hp": 15,
 "hands_state": {
  "active_celestial_form": null,
  "adrenaline_rush_uses_remaining": 0,
  "bonus_action_used_round": null,
  "celestial_damage_used_turn": null,
  "celestial_revelation_turns_remaining": 0,
  "celestial_revelation_uses_remaining": 1,
  "giant_ancestry_armed": false,
  "giant_ancestry_uses_remaining": 0,
  "healing_hands_uses_remaining": 0,
  "large_form_turns_remaining": 0,
  "large_form_uses_remaining": 0,
  "movement_budget_ft": 0,
  "movement_effect": null,
  "player_turn_counter": 0,
  "relentless_endurance_available": false,
  "temporary_hit_points": 0
 },
 "jaunt_no_uses": {
  "error": "Dev Atası kullanımı kalmadı."
 },
 "jaunt_not_cloud": {
  "error": "Bulut Devi kökeni seçili değil."
 },
 "jaunt_ok": {
  "action": "cloud_jaunt",
  "effects": {
   "ancestry_uses_remaining": 1,
   "teleport_distance_ft": 30
  },
  "message": "Bulut Devi Işınlanmasıyla 30 fitlik ışınlanma kullanıldı."
 },
 "jaunt_state": {
  "active_celestial_form": null,
  "adrenaline_rush_uses_remaining": 0,
  "bonus_action_used_round": null,
  "celestial_damage_used_turn": null,
  "celestial_revelation_turns_remaining": 0,
  "celestial_revelation_uses_remaining": 0,
  "giant_ancestry_armed": false,
  "giant_ancestry_uses_remaining": 1,
  "healing_hands_uses_remaining": 0,
  "large_form_turns_remaining": 0,
  "large_form_uses_remaining": 1,
  "movement_budget_ft": 0,
  "movement_effect": {
   "distance_ft": 30,
   "kind": "teleport"
  },
  "player_turn_counter": 0,
  "relentless_endurance_available": false,
  "temporary_hit_points": 0
 },
 "large": {
  "action": "large_form",
  "effects": {
   "duration_minutes": 10,
   "duration_turns": 100,
   "size": "Large",
   "speed_ft": 45,
   "strength_checks_advantage": true
  },
  "message": "Büyük Biçim etkinleştirildi."
 },
 "large_state": {
  "active_celestial_form": null,
  "adrenaline_rush_uses_remaining": 0,
  "bonus_action_used_round": null,
  "celestial_damage_used_turn": null,
  "celestial_revelation_turns_remaining": 0,
  "celestial_revelation_uses_remaining": 0,
  "effect_clock": {
   "last_event": {},
   "remaining_s": {
    "large_form": 600
   },
   "version": 1
  },
  "giant_ancestry_armed": false,
  "giant_ancestry_uses_remaining": 2,
  "healing_hands_uses_remaining": 0,
  "large_form_turns_remaining": 100,
  "large_form_uses_remaining": 0,
  "movement_budget_ft": 0,
  "movement_effect": {
   "kind": "large_form",
   "size": "Large",
   "speed_bonus_ft": 10
  },
  "player_turn_counter": 0,
  "relentless_endurance_available": false,
  "temporary_hit_points": 0
 },
 "large_twice": {
  "error": "Büyük Biçim uzun dinlenmeye kadar kullanıldı."
 },
 "long_again": {
  "error": "Yeni uzun dinlenmeye başlamadan önce son tamamlanmadan 16 oyun saati geçmeli."
 },
 "long_orc": {
  "action": "long_rest",
  "effects": {
   "current_hp": 20,
   "heal_source": "rest",
   "healing": 12,
   "refreshed": {
    "adrenaline_rush": 2,
    "celestial_revelation": 0,
    "giant_ancestry": 0,
    "healing_hands": 0,
    "large_form": 0,
    "relentless_endurance": false
   },
   "time_result": {
    "after": {
     "calendar": "Harptos",
     "day": 1,
     "day_index": 0,
     "detail": "1 Mirtul 1501 DR — 17:00:00",
     "display": "1 Mirtul — Akşam",
     "hour": 17,
     "local_convention": "Neverwinter local",
     "minute": 0,
     "month": "Mirtul",
     "second": 0,
     "time_of_day": "evening",
     "year": 1501
    },
    "before": {
     "calendar": "Harptos",
     "day": 1,
     "day_index": 0,
     "detail": "1 Mirtul 1501 DR — 09:00:00",
     "display": "1 Mirtul — Gündüz",
     "hour": 9,
     "local_convention": "Neverwinter local",
     "minute": 0,
     "month": "Mirtul",
     "second": 0,
     "time_of_day": "day",
     "year": 1501
    },
    "death_results": [],
    "effect_events": [],
    "elapsed_seconds": 28800,
    "interrupted": false,
    "player_known_events": [],
    "reason": "long_rest",
    "remaining_seconds": 0,
    "requested_seconds": 28800
   }
  },
  "message": "Gözlerini kapatıyorsun; uyandığında yorgunluğun gitmiş, gücün yerine gelmiş."
 },
 "long_state": {
  "active_celestial_form": null,
  "adrenaline_rush_uses_remaining": 2,
  "bonus_action_used_round": null,
  "celestial_damage_used_turn": null,
  "celestial_revelation_turns_remaining": 0,
  "celestial_revelation_uses_remaining": 0,
  "giant_ancestry_armed": false,
  "giant_ancestry_uses_remaining": 0,
  "healing_hands_uses_remaining": 0,
  "large_form_turns_remaining": 0,
  "large_form_uses_remaining": 0,
  "movement_budget_ft": 0,
  "movement_effect": null,
  "player_turn_counter": 0,
  "relentless_endurance_available": true,
  "temporary_hit_points": 0
 },
 "rev_bad": {
  "error": "Geçerli bir Göksel Tecelli biçimi seç."
 },
 "rev_state": {
  "active_celestial_form": "heavenly_wings",
  "adrenaline_rush_uses_remaining": 0,
  "bonus_action_used_round": null,
  "celestial_damage_used_turn": null,
  "celestial_revelation_turns_remaining": 10,
  "celestial_revelation_uses_remaining": 0,
  "effect_clock": {
   "last_event": {},
   "remaining_s": {
    "celestial_revelation": 60
   },
   "version": 1
  },
  "giant_ancestry_armed": false,
  "giant_ancestry_uses_remaining": 0,
  "healing_hands_uses_remaining": 1,
  "large_form_turns_remaining": 0,
  "large_form_uses_remaining": 0,
  "movement_budget_ft": 0,
  "movement_effect": {
   "kind": "flight",
   "speed_ft": 30
  },
  "player_turn_counter": 0,
  "relentless_endurance_available": false,
  "temporary_hit_points": 0
 },
 "rev_twice": {
  "error": "Göksel Tecelli uzun dinlenmeye kadar kullanıldı."
 },
 "rev_wings": {
  "action": "celestial_revelation",
  "effects": {
   "duration_turns": 10,
   "form": "heavenly_wings"
  },
  "message": "Göksel Tecelli etkinleştirildi."
 },
 "rush": {
  "action": "adrenaline_rush",
  "effects": {
   "dash_distance_ft": 60,
   "temporary_hit_points": 2
  },
  "message": "Adrenalin Patlaması kullanıldı; Dash hareketi ve geçici can kazanıldı."
 },
 "rush_state": {
  "active_celestial_form": null,
  "adrenaline_rush_uses_remaining": 2,
  "bonus_action_used_round": null,
  "celestial_damage_used_turn": null,
  "celestial_revelation_turns_remaining": 0,
  "celestial_revelation_uses_remaining": 0,
  "giant_ancestry_armed": false,
  "giant_ancestry_uses_remaining": 0,
  "healing_hands_uses_remaining": 0,
  "large_form_turns_remaining": 0,
  "large_form_uses_remaining": 0,
  "movement_budget_ft": 0,
  "movement_effect": null,
  "player_turn_counter": 0,
  "relentless_endurance_available": true,
  "temporary_hit_points": 2
 },
 "second": {
  "action": "second_wind",
  "effects": {
   "current_hp": 18,
   "heal_source": "class_feature",
   "healing": 10,
   "roll": 9,
   "uses_remaining": 1
  },
  "message": "Second Wind kullanıldı; 10 can puanı yenilendi."
 },
 "short_bad": {
  "error": "Dinlenme süresi geçersiz."
 },
 "short_bad2": {
  "error": "Dinlenme süresi geçersiz."
 },
 "short_human": {
  "action": "short_rest",
  "effects": {
   "adrenaline_rush_uses_refreshed": 0,
   "hit_dice": {
    "can_spend": true,
    "die": 10,
    "remaining": 1,
    "total": 1
   },
   "time_result": {
    "after": {
     "calendar": "Harptos",
     "day": 1,
     "day_index": 0,
     "detail": "1 Mirtul 1501 DR — 10:00:00",
     "display": "1 Mirtul — Gündüz",
     "hour": 10,
     "local_convention": "Neverwinter local",
     "minute": 0,
     "month": "Mirtul",
     "second": 0,
     "time_of_day": "day",
     "year": 1501
    },
    "before": {
     "calendar": "Harptos",
     "day": 1,
     "day_index": 0,
     "detail": "1 Mirtul 1501 DR — 09:00:00",
     "display": "1 Mirtul — Gündüz",
     "hour": 9,
     "local_convention": "Neverwinter local",
     "minute": 0,
     "month": "Mirtul",
     "second": 0,
     "time_of_day": "day",
     "year": 1501
    },
    "death_results": [],
    "effect_events": [],
    "elapsed_seconds": 3600,
    "interrupted": false,
    "player_known_events": [],
    "reason": "short_rest",
    "remaining_seconds": 0,
    "requested_seconds": 3600
   }
  },
  "message": "Kısa dinlenme tamamlandı; bu türün kısa dinlenmeyle yenilenen yeteneği yok."
 },
 "short_orc": {
  "action": "short_rest",
  "effects": {
   "adrenaline_rush_uses_refreshed": 1,
   "hit_dice": {
    "can_spend": true,
    "die": 10,
    "remaining": 1,
    "total": 1
   },
   "time_result": {
    "after": {
     "calendar": "Harptos",
     "day": 1,
     "day_index": 0,
     "detail": "1 Mirtul 1501 DR — 10:00:00",
     "display": "1 Mirtul — Gündüz",
     "hour": 10,
     "local_convention": "Neverwinter local",
     "minute": 0,
     "month": "Mirtul",
     "second": 0,
     "time_of_day": "day",
     "year": 1501
    },
    "before": {
     "calendar": "Harptos",
     "day": 1,
     "day_index": 0,
     "detail": "1 Mirtul 1501 DR — 09:00:00",
     "display": "1 Mirtul — Gündüz",
     "hour": 9,
     "local_convention": "Neverwinter local",
     "minute": 0,
     "month": "Mirtul",
     "second": 0,
     "time_of_day": "day",
     "year": 1501
    },
    "death_results": [],
    "effect_events": [],
    "elapsed_seconds": 3600,
    "interrupted": false,
    "player_known_events": [],
    "reason": "short_rest",
    "remaining_seconds": 0,
    "requested_seconds": 3600
   }
  },
  "message": "Kısa dinlenme tamamlandı; Adrenalin Patlaması kullanımları yenilendi."
 },
 "shroud": {
  "action": "celestial_revelation",
  "effects": {
   "duration_turns": 10,
   "form": "necrotic_shroud",
   "saves": [
    {
     "frightened": true,
     "resolution": {
      "ability": "charisma",
      "action_id": null,
      "advantage": false,
      "advantage_cancelled": false,
      "critical_state": null,
      "dc": 10,
      "disadvantage": false,
      "modifier_breakdown": {
       "ability_modifier": 0,
       "circumstantial_modifier": 0,
       "proficiency_modifier": 0
      },
      "outcome": "FAILURE",
      "raw_rolls": [
       1
      ],
      "resolution_id": null,
      "resolution_type": "saving_throw",
      "roll_type": "d20",
      "selected_roll": 1,
      "session_id": null,
      "target_value": 10,
      "total": 1,
      "total_modifier": 0
     },
     "save_bonus": 0,
     "save_dc": 10,
     "save_roll": 1,
     "target_id": "shroud-a"
    },
    {
     "frightened": false,
     "resolution": {
      "ability": "charisma",
      "action_id": null,
      "advantage": false,
      "advantage_cancelled": false,
      "critical_state": null,
      "dc": 10,
      "disadvantage": false,
      "modifier_breakdown": {
       "ability_modifier": 0,
       "circumstantial_modifier": 0,
       "proficiency_modifier": 0
      },
      "outcome": "SUCCESS",
      "raw_rolls": [
       20
      ],
      "resolution_id": null,
      "resolution_type": "saving_throw",
      "roll_type": "d20",
      "selected_roll": 20,
      "session_id": null,
      "target_value": 10,
      "total": 20,
      "total_modifier": 0
     },
     "save_bonus": 0,
     "save_dc": 10,
     "save_roll": 20,
     "target_id": "shroud-b"
    }
   ]
  },
  "message": "Göksel Tecelli etkinleştirildi."
 },
 "shroud_npcs": [
  2,
  null
 ],
 "spend": {
  "error": "Zar harcamak için kısa dinlenmeyi yeni bitirmiş olmalısın."
 },
 "unknown": {
  "error": "Bilinmeyen tür yeteneği."
 }
}
''')


def call(session, action, **kwargs):
    try:
        return session.resolve_species_trait_action(action, **kwargs)
    except ValueError as error:
        return {"error": str(error)}


def enemy(ident, **change):
    return {"id": ident, "name": ident, "combat_status": "active", "current_hp": 30, "max_hp": 30, "armor_class": 10,
            "attack_bonus": 0, "damage_die": 8, "damage_dice": 1, "damage_modifier": 0, "charisma_save_bonus": 0, **change}


def scrub(result):
    """Combat ids and uuids differ per run: keep the shape of the enemy turn, not its ids."""
    effects = result.get("effects", {})
    for key in ("enemy_actions", "turn_end"):
        if key in effects:
            effects[key] = f"{len(effects[key])} item(s)"
    return result


class SpeciesTraitActionCharacterization(unittest.TestCase):
    def fight(self, species, **kw):
        session = make_session(species, **kw)
        foe = enemy("foe-1")
        attack_fixture(session, foe)
        with patch("game.roll_d20", return_value=20):
            session.start_combat(foe)
        return session

    def probe_combat(self):
        out = {}
        for species, ancestry, level, actions in (
            ("Aasimar", None, 3, [("healing_hands", {}), ("short_rest", {})]),
            ("Goliath", None, 5, [("choose_giant_ancestry", {"ancestry": "fire"}), ("large_form", {})]),
            ("Goliath", "cloud", 5, [("cloud_jaunt", {})]),
            ("Orc", None, 5, [("adrenaline_rush", {}), ("long_rest", {}), ("spend_hit_die", {})]),
        ):
            session = self.fight(species, ancestry=ancestry, level=level)
            for action, kw in actions:
                with patch("game.roll_d20", return_value=20):
                    out[f"combat_{species}_{action}"] = scrub(call(session, action, **kw))
                out[f"combat_{species}_{action}_state"] = json.loads(json.dumps(
                    [session.character["species_trait_state"], session.character["current_hp"]]))
        session = make_session("Aasimar", level=3)
        a, b = enemy("shroud-a"), enemy("shroud-b")
        attack_fixture(session, a)
        attack_fixture(session, b)
        with patch("game.roll_d20", side_effect=[1, 20] * 4):
            out["shroud"] = call(session, "celestial_revelation", form="necrotic_shroud")
        out["shroud_npcs"] = [a.get("frightened_until_player_turn"), b.get("frightened_until_player_turn")]
        return out

    def scenarios(self):
        out = {}
        s = make_session("Goliath")
        out["choose_wrong_species"] = call(make_session("Human"), "choose_giant_ancestry", ancestry="fire")
        out["choose_bad"] = call(s, "choose_giant_ancestry", ancestry="nope")
        out["choose_ok"] = call(s, "choose_giant_ancestry", ancestry="cloud")
        out["choose_state"] = [s.character["giant_ancestry"], s.character["species_trait_state"]["giant_ancestry_uses_remaining"]]
        out["choose_again"] = call(s, "choose_giant_ancestry", ancestry="fire")
        out["jaunt_ok"] = call(s, "cloud_jaunt")
        out["jaunt_state"] = s.character["species_trait_state"]
        g = make_session("Goliath", ancestry="fire")
        out["jaunt_not_cloud"] = call(g, "cloud_jaunt")
        c = make_session("Goliath", ancestry="cloud")
        c.character["species_trait_state"]["giant_ancestry_uses_remaining"] = 0
        out["jaunt_no_uses"] = call(c, "cloud_jaunt")
        out["unknown"] = call(make_session("Human"), "dance")
        a = make_session("Aasimar", level=3)
        out["hands"] = call(a, "healing_hands")
        out["hands_state"] = a.character["species_trait_state"]
        out["hands_hp"] = a.character["current_hp"]
        out["hands_again"] = call(a, "healing_hands")
        w = make_session("Aasimar", level=3)
        out["rev_bad"] = call(w, "celestial_revelation", form="x")
        out["rev_wings"] = call(w, "celestial_revelation", form="heavenly_wings")
        out["rev_state"] = w.character["species_trait_state"]
        out["rev_twice"] = call(w, "celestial_revelation", form="necrotic_shroud")
        l = make_session("Goliath", level=5)
        out["large"] = call(l, "large_form")
        out["large_state"] = l.character["species_trait_state"]
        out["large_twice"] = call(l, "large_form")
        o = make_session("Orc")
        out["rush"] = call(o, "adrenaline_rush")
        out["rush_state"] = o.character["species_trait_state"]
        out["arm"] = call(make_session("Goliath", ancestry="fire"), "arm_giant_ancestry")
        out["arm_bad"] = call(make_session("Goliath", ancestry="cloud"), "arm_giant_ancestry")
        out["arm_badtype"] = call(make_session("Goliath", ancestry="fire"), "arm_giant_ancestry", armed="yes")
        out["short_orc"] = call(o, "short_rest")
        out["short_human"] = call(make_session("Human"), "short_rest")
        out["short_bad"] = call(make_session("Human"), "short_rest", elapsed_seconds=10)
        out["short_bad2"] = call(make_session("Human"), "short_rest", elapsed_seconds=3600.0)
        lr = make_session("Orc")
        lr.character["species_trait_state"]["adrenaline_rush_uses_remaining"] = 0
        out["long_orc"] = call(lr, "long_rest")
        out["long_state"] = lr.character["species_trait_state"]
        out["long_again"] = call(lr, "long_rest")
        out["spend"] = call(make_session("Human"), "spend_hit_die")
        out["second"] = call(make_session("Human"), "second_wind")
        out.update(self.probe_combat())
        return json.loads(json.dumps(out, default=str))

    def test_every_action_keeps_its_exact_result_and_state(self):
        self.assertEqual(self.scenarios(), EXPECTED)
