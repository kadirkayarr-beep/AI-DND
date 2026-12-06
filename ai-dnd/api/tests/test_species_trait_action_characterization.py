"""G4.2 batch C: pin the exact results of game_parts/combat_flow.resolve_species_trait_action before it is split.

Engine fixtures only (no campaign is started): test_species_traits.make_session, seed 17.
"""
from __future__ import annotations

import json
import re
import unittest

from typing import Any, cast
from unittest.mock import patch

import barbarian_rage
import game
import sorcery_points
from api.tests.test_dragonborn_breath import dragonborn
from api.tests.test_roadmap_c06 import created_sorcerer
from api.tests.test_roadmap_c06_barbarian import barbarian
from api.tests.test_roadmap_c16_paladin import created as created_paladin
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

EXPECTED_STATE = json.loads(r'''
{
 "barbarian_long_rest": {
  "changes": {
   "/character/current_hp": [
    3,
    14
   ],
   "/character/exhaustion": [
    2,
    1
   ],
   "/character/hit_dice/spent": [
    1,
    0
   ],
   "/character/temporary_hit_points": [
    4,
    "<absent>"
   ],
   "/world_state/campaign_time/elapsed_seconds": [
    0,
    28800
   ],
   "/world_state/last_long_rest_completed_at": [
    "<absent>",
    28800
   ],
   "/world_state/npcs[1]/frightened_until_player_turn": [
    5,
    "<absent>"
   ],
   "/world_state/npcs[1]/prone": [
    true,
    "<absent>"
   ],
   "/world_state/npcs[1]/speed_penalty_ft": [
    10,
    "<absent>"
   ],
   "/world_state/npcs[1]/speed_penalty_turns_remaining": [
    2,
    "<absent>"
   ],
   "/world_state/player_combat_status": [
    "down",
    "active"
   ],
   "/world_state/rage_v1/remaining": [
    0,
    2
   ]
  },
  "result": {
   "action": "long_rest",
   "effects": {
    "current_hp": 14,
    "heal_source": "rest",
    "healing": 11,
    "refreshed": {
     "adrenaline_rush": 0,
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
  }
 },
 "barbarian_short_rest": {
  "changes": {
   "/character/hit_dice/hp": [
    null,
    3
   ],
   "/character/hit_dice/window_second": [
    null,
    3600
   ],
   "/world_state/campaign_time/elapsed_seconds": [
    0,
    3600
   ],
   "/world_state/player_combat_status": [
    "down",
    "active"
   ],
   "/world_state/rage_v1/remaining": [
    0,
    1
   ]
  },
  "result": {
   "action": "short_rest",
   "effects": {
    "adrenaline_rush_uses_refreshed": 0,
    "hit_dice": {
     "can_spend": false,
     "die": 12,
     "remaining": 0,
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
  }
 },
 "breath_weapon": {
  "changes": {
   "/character/breath_weapon_spent": [
    "<absent>",
    1
   ],
   "/world_state/combat/actions_used": [
    [],
    [
     "player"
    ]
   ],
   "/world_state/combat/participant_records[0]/primary_action_available": [
    true,
    false
   ],
   "/world_state/combat/participant_records[1]/current_hp": [
    40,
    27
   ],
   "/world_state/combat/turn_resources/player/attack_action": [
    null,
    "<absent>"
   ],
   "/world_state/combat/turn_resources/player/attack_action/action_resource_cost": [
    "<absent>",
    1
   ],
   "/world_state/combat/turn_resources/player/attack_action/remaining_attacks": [
    "<absent>",
    0
   ],
   "/world_state/combat/turn_resources/player/attack_action/total_attacks": [
    "<absent>",
    1
   ],
   "/world_state/combat/turn_resources/player/base_action_spent": [
    false,
    true
   ],
   "/world_state/npcs[1]/current_hp": [
    40,
    27
   ]
  },
  "result": {
   "action": "breath_weapon",
   "effects": {
    "area_ft": 15,
    "damage_dice": "2d10",
    "damage_type": "fire",
    "raw_damage": 13,
    "save_dc": 12,
    "shape": "cone",
    "targets": [
     {
      "damage": 13,
      "mitigation": {
       "damage_type": "fire",
       "final_damage": 13,
       "immunity_applied": false,
       "raw_damage": 13,
       "resistance_applied": false,
       "vulnerability_applied": false
      },
      "resolution": {
       "ability": "dexterity",
       "action_id": null,
       "advantage": false,
       "advantage_cancelled": false,
       "critical_state": null,
       "dc": 12,
       "disadvantage": false,
       "modifier_breakdown": {
        "ability_modifier": 1,
        "circumstantial_modifier": 0,
        "proficiency_modifier": 0
       },
       "outcome": "FAILURE",
       "raw_rolls": [
        2
       ],
       "resolution_id": null,
       "resolution_type": "saving_throw",
       "roll_type": "d20",
       "selected_roll": 2,
       "session_id": null,
       "target_value": 12,
       "total": 3,
       "total_modifier": 1
      },
      "saved": false,
      "target_hp_after": 27,
      "target_id": "npc_002"
     }
    ],
    "trait": "breath_weapon",
    "uses_remaining": 1
   },
   "message": "Nefes Silahı (15 fit koni): Bir muhafız kurtulma zarında kaldı; 13 ateş hasarı."
  }
 },
 "breath_weapon_bad_shape": {
  "changes": {},
  "result": {
   "error": "Nefes için koni ya da hat seç."
  }
 },
 "condition_death_short_rest": {
  "changes": {
   "/world_state/player_combat_status": [
    "down",
    "active"
   ]
  },
  "result": {
   "action": "short_rest",
   "effects": {
    "rest_completed": false,
    "time_result": {
     "condition_death": true,
     "elapsed_seconds": 60,
     "interrupted": true,
     "reason": "long_rest",
     "requested_seconds": 28800
    }
   },
   "message": "Dinlenme, mevcut ölüm politikasınca kesildi."
  }
 },
 "divine_sense": {
  "changes": {
   "/character/paladin_uses/channel_divinity_spent": [
    0,
    1
   ],
   "/character/paladin_uses/divine_sense_until": [
    null,
    600
   ]
  },
  "result": {
   "action": "divine_sense",
   "effects": {
    "detected": [],
    "remaining_seconds": 600,
    "uses_remaining": 1
   },
   "message": "Divine Sense açıldı; kalan Channel Divinity: 1."
  }
 },
 "draconic_choose": {
  "changes": {
   "/character/draconic_ancestry": [
    "<absent>",
    "red"
   ]
  },
  "result": {
   "action": "choose_draconic_ancestry",
   "effects": {
    "damage_type": "fire",
    "draconic_ancestry": "red"
   },
   "message": "Ejderha Soyu seçimi kaydedildi."
  }
 },
 "draconic_choose_again": {
  "changes": {},
  "result": {
   "error": "Ejderha Soyu zaten seçilmiş; kampanya içinde değiştirilemez."
  }
 },
 "interrupted_long_rest_1800": {
  "changes": {
   "/world_state/player_combat_status": [
    "down",
    "active"
   ]
  },
  "result": {
   "action": "long_rest",
   "effects": {
    "rest_completed": false,
    "time_result": {
     "elapsed_seconds": 1800,
     "interrupted": true,
     "reason": "long_rest",
     "requested_seconds": 28800
    }
   },
   "message": "Dinlenme tamamlanmadı; önce karşılaşma için karar vermelisin."
  }
 },
 "interrupted_long_rest_4000": {
  "changes": {
   "/character/hit_dice/hp": [
    null,
    3
   ],
   "/character/hit_dice/window_second": [
    null,
    0
   ],
   "/character/paladin_uses/channel_divinity_spent": [
    1,
    0
   ],
   "/world_state/player_combat_status": [
    "down",
    "active"
   ]
  },
  "result": {
   "action": "long_rest",
   "effects": {
    "hit_dice": {
     "can_spend": true,
     "die": 10,
     "remaining": 2,
     "total": 3
    },
    "rest_completed": false,
    "short_rest_hit_dice": true,
    "time_result": {
     "elapsed_seconds": 4000,
     "interrupted": true,
     "reason": "long_rest",
     "requested_seconds": 28800
    }
   },
   "message": "Dinlenme tamamlanmadı; önce karşılaşma için karar vermelisin."
  }
 },
 "lay_on_hands": {
  "changes": {
   "/character/current_hp": [
    30,
    34
   ],
   "/character/paladin_uses/channel_divinity_spent": [
    "<absent>",
    0
   ],
   "/character/paladin_uses/divine_sense_until": [
    "<absent>",
    null
   ],
   "/character/paladin_uses/free_smite_spent": [
    "<absent>",
    0
   ],
   "/character/paladin_uses/lay_on_hands_spent": [
    "<absent>",
    4
   ],
   "/character/paladin_uses/sacred_weapon": [
    "<absent>",
    null
   ]
  },
  "result": {
   "action": "lay_on_hands",
   "effects": {
    "current_hp": 34,
    "heal_source": "class_feature",
    "healing": 4,
    "poisoned_removed": false,
    "pool_remaining": 11,
    "pool_spent": 4
   },
   "message": "Lay On Hands kullanıldı; 4 can puanı yenilendi, havuzda 11 kaldı."
  }
 },
 "lay_on_hands_too_much": {
  "changes": {},
  "result": {
   "error": "The pool does not hold that many Hit Points."
  }
 },
 "orc_long_rest": {
  "changes": {
   "/character/current_hp": [
    3,
    20
   ],
   "/character/exhaustion": [
    2,
    1
   ],
   "/character/hit_dice/spent": [
    1,
    0
   ],
   "/character/temporary_hit_points": [
    4,
    "<absent>"
   ],
   "/world_state/campaign_time/elapsed_seconds": [
    0,
    28800
   ],
   "/world_state/last_long_rest_completed_at": [
    "<absent>",
    28800
   ],
   "/world_state/npcs[1]/frightened_until_player_turn": [
    5,
    "<absent>"
   ],
   "/world_state/npcs[1]/prone": [
    true,
    "<absent>"
   ],
   "/world_state/npcs[1]/speed_penalty_ft": [
    10,
    "<absent>"
   ],
   "/world_state/npcs[1]/speed_penalty_turns_remaining": [
    2,
    "<absent>"
   ],
   "/world_state/player_combat_status": [
    "down",
    "active"
   ]
  },
  "result": {
   "action": "long_rest",
   "effects": {
    "current_hp": 20,
    "heal_source": "rest",
    "healing": 17,
    "refreshed": {
     "adrenaline_rush": 0,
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
  }
 },
 "orc_short_rest": {
  "changes": {
   "/character/hit_dice/hp": [
    null,
    3
   ],
   "/character/hit_dice/window_second": [
    null,
    3600
   ],
   "/world_state/campaign_time/elapsed_seconds": [
    0,
    3600
   ],
   "/world_state/player_combat_status": [
    "down",
    "active"
   ]
  },
  "result": {
   "action": "short_rest",
   "effects": {
    "adrenaline_rush_uses_refreshed": 0,
    "hit_dice": {
     "can_spend": false,
     "die": 10,
     "remaining": 0,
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
  }
 },
 "paladin_long_rest": {
  "changes": {
   "/character/current_hp": [
    3,
    28
   ],
   "/character/exhaustion": [
    2,
    1
   ],
   "/character/hit_dice/spent": [
    1,
    0
   ],
   "/character/paladin_uses/channel_divinity_spent": [
    1,
    0
   ],
   "/character/paladin_uses/free_smite_spent": [
    1,
    0
   ],
   "/character/paladin_uses/lay_on_hands_spent": [
    3,
    0
   ],
   "/character/temporary_hit_points": [
    4,
    "<absent>"
   ],
   "/world_state/campaign_time/elapsed_seconds": [
    0,
    28800
   ],
   "/world_state/last_long_rest_completed_at": [
    "<absent>",
    28800
   ],
   "/world_state/npcs[1]/frightened_until_player_turn": [
    5,
    "<absent>"
   ],
   "/world_state/npcs[1]/prone": [
    true,
    "<absent>"
   ],
   "/world_state/npcs[1]/speed_penalty_ft": [
    10,
    "<absent>"
   ],
   "/world_state/npcs[1]/speed_penalty_turns_remaining": [
    2,
    "<absent>"
   ],
   "/world_state/player_combat_status": [
    "down",
    "active"
   ],
   "/world_state/spellcasting_v1/slots/1": [
    0,
    3
   ]
  },
  "result": {
   "action": "long_rest",
   "effects": {
    "current_hp": 28,
    "heal_source": "rest",
    "healing": 25,
    "refreshed": {
     "adrenaline_rush": 0,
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
  }
 },
 "paladin_short_rest": {
  "changes": {
   "/character/hit_dice/hp": [
    null,
    3
   ],
   "/character/hit_dice/window_second": [
    null,
    3600
   ],
   "/character/paladin_uses/channel_divinity_spent": [
    1,
    0
   ],
   "/world_state/campaign_time/elapsed_seconds": [
    0,
    3600
   ],
   "/world_state/player_combat_status": [
    "down",
    "active"
   ]
  },
  "result": {
   "action": "short_rest",
   "effects": {
    "adrenaline_rush_uses_refreshed": 0,
    "hit_dice": {
     "can_spend": true,
     "die": 10,
     "remaining": 2,
     "total": 3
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
  }
 },
 "sorcerer_long_rest": {
  "changes": {
   "/character/current_hp": [
    3,
    8
   ],
   "/character/exhaustion": [
    2,
    1
   ],
   "/character/hit_dice/spent": [
    1,
    0
   ],
   "/character/temporary_hit_points": [
    4,
    "<absent>"
   ],
   "/world_state/campaign_time/elapsed_seconds": [
    0,
    28800
   ],
   "/world_state/last_long_rest_completed_at": [
    "<absent>",
    28800
   ],
   "/world_state/npcs[1]/frightened_until_player_turn": [
    5,
    "<absent>"
   ],
   "/world_state/npcs[1]/prone": [
    true,
    "<absent>"
   ],
   "/world_state/npcs[1]/speed_penalty_ft": [
    10,
    "<absent>"
   ],
   "/world_state/npcs[1]/speed_penalty_turns_remaining": [
    2,
    "<absent>"
   ],
   "/world_state/player_combat_status": [
    "down",
    "active"
   ],
   "/world_state/spellcasting_v1/slots/1": [
    0,
    2
   ]
  },
  "result": {
   "action": "long_rest",
   "effects": {
    "current_hp": 8,
    "heal_source": "rest",
    "healing": 5,
    "refreshed": {
     "adrenaline_rush": 0,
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
  }
 },
 "sorcerer_short_rest": {
  "changes": {
   "/character/hit_dice/hp": [
    null,
    3
   ],
   "/character/hit_dice/window_second": [
    null,
    3600
   ],
   "/world_state/campaign_time/elapsed_seconds": [
    0,
    3600
   ],
   "/world_state/player_combat_status": [
    "down",
    "active"
   ]
  },
  "result": {
   "action": "short_rest",
   "effects": {
    "adrenaline_rush_uses_refreshed": 0,
    "hit_dice": {
     "can_spend": false,
     "die": 6,
     "remaining": 0,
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
  }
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


class TestSpeciesTraitActionCharacterization(unittest.TestCase):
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


UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


def plain(value):
    """JSON round trip with every uuid blanked: ids differ per run, nothing else may."""
    return json.loads(UUID.sub("<uuid>", json.dumps(value, sort_keys=True, default=str)))


def flat(value, path=""):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from flat(item, f"{path}/{key}")
    elif isinstance(value, list) and any(isinstance(item, (dict, list)) for item in value):
        for index, item in enumerate(value):
            yield from flat(item, f"{path}[{index}]")
    else:
        yield path, value


def whole(session):
    return dict(flat(plain({"character": session.character, "world_state": session.world_state})))


def changes(before, after):
    """Every leaf of character and world_state that a call added, removed or changed: path -> [before, after]."""
    return {path: [before.get(path, "<absent>"), after.get(path, "<absent>")]
            for path in sorted(set(before) | set(after)) if before.get(path, "<absent>") != after.get(path, "<absent>")}


def worn(session, action, **kwargs):
    """Run one action and return its result plus the exact set of changes it made to the whole saved state."""
    before = whole(session)
    result = call(session, action, **kwargs)
    return {"result": plain(result), "changes": changes(before, whole(session))}


def spend_everything(session):
    """Leave every rest-restored resource spent, so a rest has something to give back."""
    character, world = session.character, session.world_state
    character["current_hp"] = 3
    character["exhaustion"] = 2
    character["temporary_hit_points"] = 4
    character["hit_dice"] = {"spent": 1, "window_second": None, "hp": None}
    world["player_combat_status"] = "down"
    if "spellcasting_v1" in world:
        world["spellcasting_v1"]["slots"] = {level: 0 for level in world["spellcasting_v1"]["slots"]}
    if character.get("class") == "Paladin":
        character["paladin_uses"] = {"lay_on_hands_spent": 3, "channel_divinity_spent": 1, "free_smite_spent": 1,
                                     "divine_sense_until": None, "sacred_weapon": None}
    if barbarian_rage.KEY in world:
        world[barbarian_rage.KEY]["remaining"] = 0
    if sorcery_points.KEY in world:
        world[sorcery_points.KEY]["remaining"] = 0
    world["npcs"].append({"id": "pop-me", "name": "Pop Me", "location": world["location"], "frightened_until_player_turn": 5,
                          "speed_penalty_ft": 10, "speed_penalty_turns_remaining": 2, "prone": True})


def interrupted(seconds):
    return {"interrupted": True, "elapsed_seconds": seconds, "requested_seconds": 28800, "reason": "long_rest"}


class TestSpeciesTraitActionWholeState(unittest.TestCase):
    def scenarios(self):
        out = {}
        for name, make in (("paladin", lambda: created_paladin(3)), ("barbarian", barbarian), ("sorcerer", created_sorcerer),
                           ("orc", lambda: make_session("Orc"))):
            for rest in ("short_rest", "long_rest"):
                session = make()
                session.commit_location_change("tavern")
                session.ensure_campaign_clock()
                spend_everything(session)
                out[f"{name}_{rest}"] = worn(session, rest)
        for seconds in (4000, 1800):
            session = created_paladin(3)
            session.ensure_campaign_clock()
            spend_everything(session)
            with patch.object(game, "advance_campaign_time", return_value=interrupted(seconds)):
                out[f"interrupted_long_rest_{seconds}"] = worn(session, "long_rest")
        session = created_paladin(3)
        session.ensure_campaign_clock()
        spend_everything(session)
        with patch.object(game, "advance_campaign_time", return_value={**interrupted(60), "condition_death": True}):
            out["condition_death_short_rest"] = worn(session, "short_rest")
        session = created_paladin(3)
        session.ensure_campaign_clock()
        session.character.update(max_hp=60, current_hp=30)
        out["lay_on_hands"] = worn(session, "lay_on_hands", healing_amount=4, remove_poisoned=False)
        out["lay_on_hands_too_much"] = worn(session, "lay_on_hands", healing_amount=99, remove_poisoned=False)
        out["divine_sense"] = worn(session, "divine_sense")
        session = make_session("Dragonborn", level=5)
        out["draconic_choose"] = worn(session, "choose_draconic_ancestry", draconic_ancestry="red")
        out["draconic_choose_again"] = worn(session, "choose_draconic_ancestry", draconic_ancestry="blue")
        session, npc = dragonborn(level=5)
        npc_id = cast(Any, npc)["id"]
        with patch.object(session, "roll_damage", return_value=13), patch.object(session, "roll_d20", return_value=2):
            out["breath_weapon"] = worn(session, "breath_weapon", shape="cone", target_id=npc_id)
        out["breath_weapon_bad_shape"] = worn(session, "breath_weapon", shape="sphere", target_id=npc_id)
        return out

    def test_every_rest_and_feature_keeps_its_exact_whole_state_changes(self):
        self.assertEqual(self.scenarios(), EXPECTED_STATE)
