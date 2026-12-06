"""G4.2 batch C: pin game_parts/new_game.initialize_game (return value, character writes, printed lines) before it is split.

Engine fixtures only: a fresh GameSession(seed=17); the creation menus are replaced with fixed answers, no random.
"""
from __future__ import annotations

import contextlib
import json
import unittest
from unittest.mock import patch

import game

EXPECTED = json.loads(r'''
{
 "interactive_normal": {
  "character": {
   "armor_class": 12,
   "charisma": 8,
   "charisma_mod": -1,
   "class": "Wizard",
   "constitution": 13,
   "constitution_mod": 1,
   "current_hp": 7,
   "dexterity": 14,
   "dexterity_mod": 2,
   "intelligence": 12,
   "intelligence_mod": 1,
   "level": 1,
   "max_hp": 7,
   "modifiers": {
    "charisma": -1,
    "constitution": 1,
    "dexterity": 2,
    "intelligence": 1,
    "strength": 2,
    "wisdom": 0
   },
   "name": "Aria",
   "proficiency_bonus": 2,
   "proficient_skills": [
    "Arcana",
    "History"
   ],
   "race": "Elf",
   "strength": 15,
   "strength_mod": 2,
   "wisdom": 10,
   "wisdom_mod": 0
  },
  "inputs_left": 0,
  "lines": [
   "===================================",
   "       UNWRITTEN",
   "===================================",
   "Oyuna hoş geldin.\n",
   "=== KARAKTER OLUŞTURMA ===",
   "---------------------------",
   "1. Normal karakter oluştur",
   "2. 🎲 Tamamen random karakter",
   "❌ Lütfen 1 veya 2 seç.",
   "",
   "===================================",
   "       KARAKTERİN OLUŞTURULDU",
   "===================================",
   "İsim: Aria",
   "Irk: Elf",
   "Sınıf: Wizard",
   "",
   "LEVEL: 1",
   "HP: 7 / 7",
   "AC: 12",
   "Proficiency Bonus: + 2",
   "",
   "IRK ÖZELLİKLERİ",
   "---------------------------",
   "- Darkvision",
   "- Elven Lineage",
   "- Fey Ancestry",
   "- Keen Senses",
   "- Trance",
   "",
   "SINIF ÖZELLİKLERİ",
   "---------------------------",
   "- Spellcasting",
   "- Arcane Recovery",
   "",
   "SKILL PROFICIENCIES",
   "---------------------------",
   "- Arcana (INTELLIGENCE)",
   "- History (INTELLIGENCE)",
   "",
   "INVENTORY",
   "---------------------------",
   "- Macera çantası",
   "- Kılıç",
   "",
   "STATLAR",
   "---------------------------",
   "STR: 15",
   "DEX: 14",
   "CON: 13",
   "INT: 12",
   "WIS: 10",
   "CHA: 8",
   "",
   "MODIFIERLAR",
   "---------------------------",
   "STR: 2",
   "DEX: 2",
   "CON: 1",
   "INT: 1",
   "WIS: 0",
   "CHA: -1",
   "",
   "SAVAŞ BİLGİLERİ",
   "---------------------------",
   "Level: 1",
   "HP: 7 / 7",
   "AC: 12",
   "Proficiency Bonus: + 2",
   "==================================="
  ],
  "result": {
   "armor_class": 12,
   "class": "Wizard",
   "current_hp": 7,
   "level": 1,
   "max_hp": 7,
   "modifiers": {
    "charisma": -1,
    "constitution": 1,
    "dexterity": 2,
    "intelligence": 1,
    "strength": 2,
    "wisdom": 0
   },
   "name": "Aria",
   "proficient_skills": [
    "Arcana",
    "History"
   ],
   "race": "Elf"
  }
 },
 "interactive_random": {
  "character": {
   "armor_class": 13,
   "charisma": 14,
   "charisma_mod": 2,
   "class": "Rogue",
   "constitution": 12,
   "constitution_mod": 1,
   "current_hp": 9,
   "dexterity": 16,
   "dexterity_mod": 3,
   "intelligence": 11,
   "intelligence_mod": 0,
   "level": 1,
   "max_hp": 9,
   "modifiers": {
    "charisma": 2,
    "constitution": 1,
    "dexterity": 3,
    "intelligence": 0,
    "strength": 0,
    "wisdom": -1
   },
   "name": "Rogue Rex",
   "proficiency_bonus": 2,
   "proficient_skills": [
    "Stealth",
    "Acrobatics"
   ],
   "race": "Human",
   "strength": 10,
   "strength_mod": 0,
   "wisdom": 9,
   "wisdom_mod": -1
  },
  "inputs_left": 0,
  "lines": [
   "===================================",
   "       UNWRITTEN",
   "===================================",
   "Oyuna hoş geldin.\n",
   "=== KARAKTER OLUŞTURMA ===",
   "---------------------------",
   "1. Normal karakter oluştur",
   "2. 🎲 Tamamen random karakter",
   "",
   "===================================",
   "       KARAKTERİN OLUŞTURULDU",
   "===================================",
   "İsim: Rogue Rex",
   "Irk: Human",
   "Sınıf: Rogue",
   "",
   "LEVEL: 1",
   "HP: 9 / 9",
   "AC: 13",
   "Proficiency Bonus: + 2",
   "",
   "IRK ÖZELLİKLERİ",
   "---------------------------",
   "- Resourceful",
   "- Skillful",
   "- Versatile",
   "",
   "SINIF ÖZELLİKLERİ",
   "---------------------------",
   "- Sneak Attack",
   "- Thieves' Cant",
   "",
   "SKILL PROFICIENCIES",
   "---------------------------",
   "- Stealth (DEXTERITY)",
   "- Acrobatics (DEXTERITY)",
   "",
   "INVENTORY",
   "---------------------------",
   "- Macera çantası",
   "- Kılıç",
   "",
   "STATLAR",
   "---------------------------",
   "STR: 10",
   "DEX: 16",
   "CON: 12",
   "INT: 11",
   "WIS: 9",
   "CHA: 14",
   "",
   "MODIFIERLAR",
   "---------------------------",
   "STR: 0",
   "DEX: 3",
   "CON: 1",
   "INT: 0",
   "WIS: -1",
   "CHA: 2",
   "",
   "SAVAŞ BİLGİLERİ",
   "---------------------------",
   "Level: 1",
   "HP: 9 / 9",
   "AC: 13",
   "Proficiency Bonus: + 2",
   "==================================="
  ],
  "result": {
   "armor_class": 13,
   "class": "Rogue",
   "current_hp": 9,
   "level": 1,
   "max_hp": 9,
   "modifiers": {
    "charisma": 2,
    "constitution": 1,
    "dexterity": 3,
    "intelligence": 0,
    "strength": 0,
    "wisdom": -1
   },
   "name": "Rogue Rex",
   "proficient_skills": [
    "Stealth",
    "Acrobatics"
   ],
   "race": "Human"
  }
 },
 "quiet_int_choice": {
  "character": {
   "armor_class": 12,
   "charisma": 10,
   "charisma_mod": 0,
   "class": "Fighter",
   "constitution": 14,
   "constitution_mod": 2,
   "current_hp": 12,
   "dexterity": 14,
   "dexterity_mod": 2,
   "intelligence": 10,
   "intelligence_mod": 0,
   "level": 1,
   "max_hp": 12,
   "modifiers": {
    "charisma": 0,
    "constitution": 2,
    "dexterity": 2,
    "intelligence": 0,
    "strength": 3,
    "wisdom": 1
   },
   "name": "TestHero",
   "proficiency_bonus": 2,
   "proficient_skills": [
    "Athletics",
    "Perception"
   ],
   "race": "Human",
   "strength": 16,
   "strength_mod": 3,
   "wisdom": 12,
   "wisdom_mod": 1
  },
  "inputs_left": 0,
  "lines": [],
  "result": {
   "armor_class": 12,
   "class": "Fighter",
   "current_hp": 12,
   "level": 1,
   "max_hp": 12,
   "modifiers": {
    "charisma": 0,
    "constitution": 2,
    "dexterity": 2,
    "intelligence": 0,
    "strength": 3,
    "wisdom": 1
   },
   "name": "TestHero",
   "proficient_skills": [
    "Athletics",
    "Perception"
   ],
   "race": "Human"
  }
 },
 "quiet_normal": {
  "character": {
   "armor_class": 12,
   "charisma": 10,
   "charisma_mod": 0,
   "class": "Fighter",
   "constitution": 14,
   "constitution_mod": 2,
   "current_hp": 12,
   "dexterity": 14,
   "dexterity_mod": 2,
   "intelligence": 10,
   "intelligence_mod": 0,
   "level": 1,
   "max_hp": 12,
   "modifiers": {
    "charisma": 0,
    "constitution": 2,
    "dexterity": 2,
    "intelligence": 0,
    "strength": 3,
    "wisdom": 1
   },
   "name": "TestHero",
   "proficiency_bonus": 2,
   "proficient_skills": [
    "Athletics",
    "Perception"
   ],
   "race": "Human",
   "strength": 16,
   "strength_mod": 3,
   "wisdom": 12,
   "wisdom_mod": 1
  },
  "inputs_left": 0,
  "lines": [],
  "result": {
   "armor_class": 12,
   "class": "Fighter",
   "current_hp": 12,
   "level": 1,
   "max_hp": 12,
   "modifiers": {
    "charisma": 0,
    "constitution": 2,
    "dexterity": 2,
    "intelligence": 0,
    "strength": 3,
    "wisdom": 1
   },
   "name": "TestHero",
   "proficient_skills": [
    "Athletics",
    "Perception"
   ],
   "race": "Human"
  }
 },
 "quiet_other_choice": {
  "character": {
   "armor_class": 12,
   "charisma": 10,
   "charisma_mod": 0,
   "class": "Fighter",
   "constitution": 14,
   "constitution_mod": 2,
   "current_hp": 12,
   "dexterity": 14,
   "dexterity_mod": 2,
   "intelligence": 10,
   "intelligence_mod": 0,
   "level": 1,
   "max_hp": 12,
   "modifiers": {
    "charisma": 0,
    "constitution": 2,
    "dexterity": 2,
    "intelligence": 0,
    "strength": 3,
    "wisdom": 1
   },
   "name": "TestHero",
   "proficiency_bonus": 2,
   "proficient_skills": [
    "Athletics",
    "Perception"
   ],
   "race": "Human",
   "strength": 16,
   "strength_mod": 3,
   "wisdom": 12,
   "wisdom_mod": 1
  },
  "inputs_left": 0,
  "lines": [],
  "result": {
   "armor_class": 12,
   "class": "Fighter",
   "current_hp": 12,
   "level": 1,
   "max_hp": 12,
   "modifiers": {
    "charisma": 0,
    "constitution": 2,
    "dexterity": 2,
    "intelligence": 0,
    "strength": 3,
    "wisdom": 1
   },
   "name": "TestHero",
   "proficient_skills": [
    "Athletics",
    "Perception"
   ],
   "race": "Human"
  }
 },
 "quiet_random": {
  "character": {
   "armor_class": 12,
   "charisma": 10,
   "charisma_mod": 0,
   "class": "Fighter",
   "constitution": 14,
   "constitution_mod": 2,
   "current_hp": 12,
   "dexterity": 14,
   "dexterity_mod": 2,
   "intelligence": 10,
   "intelligence_mod": 0,
   "level": 1,
   "max_hp": 12,
   "modifiers": {
    "charisma": 0,
    "constitution": 2,
    "dexterity": 2,
    "intelligence": 0,
    "strength": 3,
    "wisdom": 1
   },
   "name": "TestHero",
   "proficiency_bonus": 2,
   "proficient_skills": [
    "Athletics",
    "Perception"
   ],
   "race": "Human",
   "strength": 16,
   "strength_mod": 3,
   "wisdom": 12,
   "wisdom_mod": 1
  },
  "inputs_left": 0,
  "lines": [],
  "result": {
   "armor_class": 12,
   "class": "Fighter",
   "current_hp": 12,
   "level": 1,
   "max_hp": 12,
   "modifiers": {
    "charisma": 0,
    "constitution": 2,
    "dexterity": 2,
    "intelligence": 0,
    "strength": 3,
    "wisdom": 1
   },
   "name": "TestHero",
   "proficient_skills": [
    "Athletics",
    "Perception"
   ],
   "race": "Human"
  }
 }
}
''')


def run(creation_choice=None, inputs=(), **patches):
    session = game.GameSession(seed=17)
    lines = []
    answers = iter(inputs)
    with patch.multiple(game, **patches) if patches else contextlib.nullcontext():
        result = session.initialize_game(
            creation_choice=creation_choice, input_fn=lambda prompt="": next(answers),
            print_fn=lambda *args: lines.append(" ".join(str(a) for a in args)))
    return {"result": result, "character": json.loads(json.dumps(session.character, default=str)), "lines": lines,
            "inputs_left": len(list(answers))}


class TestNewGameCharacterization(unittest.TestCase):
    def scenarios(self):
        menus = iter(["Elf", "Wizard"])
        return {
            "quiet_normal": run("1"),
            "quiet_random": run("2"),
            "quiet_int_choice": run(2),
            "quiet_other_choice": run("9"),
            "interactive_normal": run(
                None, ["x", "1", "Aria"],
                choose_option=lambda title, options: next(menus),
                assign_stats=lambda: (15, 14, 13, 12, 10, 8),
                choose_skill_proficiencies=lambda character_class: ["Arcana", "History"]),
            "interactive_random": run(
                None, [" 2 "],
                create_random_character=lambda: ("Rogue Rex", "Human", "Rogue", 10, 16, 12, 11, 9, 14, ["Stealth", "Acrobatics"])),
        }

    def test_every_creation_path_keeps_its_exact_result_and_text(self):
        self.assertEqual(self.scenarios(), EXPECTED)
