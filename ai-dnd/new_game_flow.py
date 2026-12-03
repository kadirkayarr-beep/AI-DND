"""New-game character creation: the terminal prompts, the picks and the character sheet, one step each.

Split out of game_parts/new_game.initialize_game (G4.2 batch C): the same prompts, picks, character writes and printed
lines in the same order. Engine names are read as game.<name> so a patch on game still reaches them.
"""
from typing import Any

import game


def _session() -> Any:
    """The engine session; typed Any because game._session() reads as Optional to the type checker."""
    return game._session()


def _ask_creation_choice(input_fn, print_fn):
    print_fn("=" * 35)
    print_fn("       UNWRITTEN")
    print_fn("=" * 35)
    print_fn("Oyuna hoş geldin.\n")
    print_fn("=== KARAKTER OLUŞTURMA ===")
    print_fn("---------------------------")
    print_fn("1. Normal karakter oluştur")
    print_fn("2. 🎲 Tamamen random karakter")
    while True:
        creation_choice = input_fn("\nSeçimin: ").strip()
        if creation_choice in ("1", "2"):
            return creation_choice
        print_fn("❌ Lütfen 1 veya 2 seç.")


def _random_picks(interactive):
    """(name, race, class, six ability scores, skills) of the random character, or the quiet defaults for imported callers."""
    if interactive:
        return game.create_random_character()
    # Stable, quiet defaults give imported callers a valid game state.
    return ("TestHero", "Human", "Fighter", 16, 14, 14, 10, 12, 10, ["Athletics", "Perception"])


def _normal_picks(interactive, input_fn):
    character_name = input_fn("\nKarakterinin adı: ") if interactive else "TestHero"
    character_race = game.choose_option("=== IRK SEÇ ===", game.RACES) if interactive else "Human"
    character_class = game.choose_option("=== SINIF SEÇ ===", game.CLASSES) if interactive else "Fighter"
    if interactive:
        (
            strength,
            dexterity,
            constitution,
            intelligence,
            wisdom,
            charisma
        ) = game.assign_stats()
        proficient_skills = game.choose_skill_proficiencies(character_class)
    else:
        strength, dexterity, constitution = 16, 14, 14
        intelligence, wisdom, charisma = 10, 12, 10
        proficient_skills = ["Athletics", "Perception"]
    return (character_name, character_race, character_class, strength, dexterity, constitution,
            intelligence, wisdom, charisma, proficient_skills)


def _write_character(picks):
    """Derive modifiers, hit points and armor class from the picks and write them to the session character."""
    (character_name, character_race, character_class, strength, dexterity, constitution,
     intelligence, wisdom, charisma, proficient_skills) = picks
    strength_mod = game.get_modifier(strength)
    dexterity_mod = game.get_modifier(dexterity)
    constitution_mod = game.get_modifier(constitution)
    intelligence_mod = game.get_modifier(intelligence)
    wisdom_mod = game.get_modifier(wisdom)
    charisma_mod = game.get_modifier(charisma)
    modifiers = {
        "strength": strength_mod,
        "dexterity": dexterity_mod,
        "constitution": constitution_mod,
        "intelligence": intelligence_mod,
        "wisdom": wisdom_mod,
        "charisma": charisma_mod,
    }
    level = 1
    proficiency_bonus = 2
    max_hp = game.calculate_hp(character_class, constitution_mod)
    current_hp = max_hp
    armor_class = game.calculate_ac(
        character_class,
        dexterity_mod,
        constitution_mod,
        wisdom_mod,
    )
    _session().character.update({
        "name": character_name, "race": character_race, "class": character_class,
        "strength": strength, "dexterity": dexterity, "constitution": constitution,
        "intelligence": intelligence, "wisdom": wisdom, "charisma": charisma,
        "proficient_skills": proficient_skills, "level": level,
        "proficiency_bonus": proficiency_bonus, "max_hp": max_hp,
        "current_hp": current_hp, "armor_class": armor_class,
        "strength_mod": strength_mod, "dexterity_mod": dexterity_mod,
        "constitution_mod": constitution_mod, "intelligence_mod": intelligence_mod,
        "wisdom_mod": wisdom_mod, "charisma_mod": charisma_mod, "modifiers": modifiers,
    })
    return {
        "name": character_name, "race": character_race, "class": character_class, "level": level,
        "proficiency_bonus": proficiency_bonus, "max_hp": max_hp, "current_hp": current_hp, "armor_class": armor_class,
        "scores": (strength, dexterity, constitution, intelligence, wisdom, charisma),
        "mods": (strength_mod, dexterity_mod, constitution_mod, intelligence_mod, wisdom_mod, charisma_mod),
        "modifiers": modifiers, "proficient_skills": proficient_skills,
    }


def _print_sheet(print_fn, sheet, world_state):
    character_name, character_race, character_class = sheet["name"], sheet["race"], sheet["class"]
    level, proficiency_bonus = sheet["level"], sheet["proficiency_bonus"]
    max_hp, current_hp, armor_class = sheet["max_hp"], sheet["current_hp"], sheet["armor_class"]
    print_fn()
    print_fn("=" * 35)
    print_fn("       KARAKTERİN OLUŞTURULDU")
    print_fn("=" * 35)
    print_fn("İsim:", character_name)
    print_fn("Irk:", character_race)
    print_fn("Sınıf:", character_class)
    print_fn()
    print_fn("LEVEL:", level)
    print_fn("HP:", current_hp, "/", max_hp)
    print_fn("AC:", armor_class)
    print_fn("Proficiency Bonus: +", proficiency_bonus)
    print_fn()
    print_fn("IRK ÖZELLİKLERİ")
    print_fn("---------------------------")
    for feature in game.RACE_FEATURES[character_race]:
        print_fn("-", feature)
    print_fn()
    print_fn("SINIF ÖZELLİKLERİ")
    print_fn("---------------------------")
    for feature in game.CLASS_FEATURES[character_class]:
        print_fn("-", feature)
    print_fn()
    print_fn("SKILL PROFICIENCIES")
    print_fn("---------------------------")
    for skill in sheet["proficient_skills"]:
        print_fn("-", skill, "(" + game.SKILLS[skill].upper() + ")")
    print_fn()
    print_fn("INVENTORY")
    print_fn("---------------------------")
    for item in world_state["inventory"]:
        print_fn("-", item)
    print_fn()
    labels = ("STR", "DEX", "CON", "INT", "WIS", "CHA")
    print_fn("STATLAR")
    print_fn("---------------------------")
    for label, value in zip(labels, sheet["scores"], strict=True):
        print_fn(f"{label}:", value)
    print_fn()
    print_fn("MODIFIERLAR")
    print_fn("---------------------------")
    for label, value in zip(labels, sheet["mods"], strict=True):
        print_fn(f"{label}:", value)
    print_fn()
    print_fn("SAVAŞ BİLGİLERİ")
    print_fn("---------------------------")
    print_fn("Level:", level)
    print_fn("HP:", current_hp, "/", max_hp)
    print_fn("AC:", armor_class)
    print_fn("Proficiency Bonus: +", proficiency_bonus)
    print_fn("=" * 35)


def initialize(creation_choice=None, input_fn=input, print_fn=print):
    world_state = _session().world_state
    interactive = creation_choice is None
    if interactive:
        creation_choice = _ask_creation_choice(input_fn, print_fn)
    else:
        creation_choice = str(creation_choice)
    picks: Any = _random_picks(interactive) if creation_choice == "2" else _normal_picks(interactive, input_fn)
    sheet = _write_character(picks)
    if interactive:
        _print_sheet(print_fn, sheet, world_state)
    return {
        "name": sheet["name"],
        "race": sheet["race"],
        "class": sheet["class"],
        "level": sheet["level"],
        "current_hp": sheet["current_hp"],
        "max_hp": sheet["max_hp"],
        "armor_class": sheet["armor_class"],
        "modifiers": sheet["modifiers"].copy(),
        "proficient_skills": list(sheet["proficient_skills"]),
    }
