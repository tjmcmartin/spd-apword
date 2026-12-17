from functools import reduce
from typing import Any

from rule_builder.rules import True_, Rule, And, AtLeast, Has, HasAll, HasAllCounts, Or, HasAnyCount, CanReachRegion
from worlds.shattered_pixel_dungeon import CHARACTERS, SPECIAL_ROOMS, LOCKED_ROOMS, ENEMIES
from worlds.shattered_pixel_dungeon.locations import BOSSES
from worlds.shattered_pixel_dungeon.names import item_names as names

def can_upgrade(level: int) -> Rule:
    #TODO change this for progressive sou
    return Has(names.scroll_of_upgrade)
    # Has(names.scroll_of_upgrade, count=level)

def can_wear(strength: int) -> Rule:
    #TODO change for progressive strength, maybe add an sou?
    return Has(names.potion_of_strength)
    #( Has(names.potion_of_strength, count=(strength-10)) | (Has(names.potion_of_strength, count=(strength-11)) & can_upgrade( (strength-10)//2 )) )

def can_wear_armor(tier: int) -> Rule:
    return can_wear(10 + 2*tier) & Has(names.progressive_armor, count=tier)

def can_wear_weapon(tier: int) -> Rule:
    return can_wear(10 + 2*tier) & Has(names.progressive_weapon, count=tier)

def can_wear_all(tier: int) -> Rule:
    return can_wear_armor(tier) & can_wear_weapon(tier)

def has_max_level(character: str, level: int) -> Rule:
    return Has(f"{character} Progressive Max Level", count=(level-1))

def can_reach_floor(floor: int, character: str) -> Rule :
    return FLOOR_RULES[character][floor] & Or(*[can_kill(enemy, character) for enemy in ENEMIES[floor]])

def can_kill(enemy: str, character: str) -> Rule:
    return ENEMY_RULES[character][enemy]

def can_defeat_boss(boss: str, character: str) -> Rule:
    return BOSS_RULES[character][boss]

ROOM_RULES: dict[str, Rule] = {

    "Traps Room" : Has(names.potion_of_levitation),
    "Magical Fire Room" : Has(names.potion_of_frost),
    "Pool Room" : Has(names.potion_of_invisibility),
    "Sentry Room" : Has(names.potion_of_haste),
    "Storage Room" : Has(names.potion_of_liquid_flame),
    "Toxic Gas Room" : Has(names.potion_of_purity),
    "Pit Room" : Has(names.crystal_key),

}

ROOM_RULES |= { room : Has(names.iron_key) for room in LOCKED_ROOMS }

def get_room_rule(room: str, character: str) -> Rule:
    return ROOM_RULES[room] & CanReachRegion(f"{character} Floor 15")

def can_goal() -> Rule:
    return ( HasAnyCount( {f"{character} Progressive Max Level": 20 for character in CHARACTERS })
            & can_wear(18) & Has(names.scroll_of_upgrade)
            & Or(*[can_reach_floor(25, character) for character in CHARACTERS]) )

# FLOOR_RULES: dict[ str, list[Rule] ] = { character: [
#
#     ########### SEWERS ##########
#     True_(),
#     True_(),
#     True_(),
#     True_(),
#     True_(),
#
#     ########### PRISON ###########
#     can_defeat_boss("Goo", character),
#     True_(),
#     True_(),
#     True_(),
#     True_(),
#
#     ########### CAVES ##########
#     can_defeat_boss("Tengu", character),
#     True_(),
#     True_(),
#     True_(),
#     True_(),
#
#     ########## CITY ##########
#     can_defeat_boss("DM300", character),
#     True_(),
#     True_(),
#     True_(),
#     True_(),
#
#     ########## HALLS ##########
#     can_defeat_boss("Dwarf King", character),
#     True_(),
#     True_(),
#     True_(),
#     True_(),
#
#     can_defeat_boss("Yog Dzewa", character)
#
# ] for character in CHARACTERS }


ENEMY_RULES: dict[str, dict[str, Rule]] = {
    "Warrior" : {
        "Rat" : True_(),
        "Snake" : True_(),
        "Gnoll" : has_max_level("Warrior", 2),
        "Swarm" : has_max_level("Warrior", 2),
        "Crab" : has_max_level("Warrior", 3) | ( has_max_level("Warrior", 2) | can_wear_armor(1) ),
        "Slime" : has_max_level("Warrior", 4) & ( has_max_level("Warrior", 2) | can_wear_all(1) ),
        "Skeleton" : has_max_level("Warrior", 6) & can_wear_all(1),
        "Thief" : has_max_level("Warrior", 6) & can_wear_all(1),
        "DM100" : has_max_level("Warrior", 6) & can_wear_all(1),
        "Guard" : has_max_level("Warrior", 8) & can_wear_all(2),
        "Necromancer" : has_max_level("Warrior", 9) & can_wear_all(2),
        "Bat" : has_max_level("Warrior", 13) & can_wear_all(2),
        "Brute" : has_max_level("Warrior", 13) & can_wear_all(2),
        "Shaman" : has_max_level("Warrior", 12) & can_wear_all(2),
        "Spinner" : has_max_level("Warrior", 15) & can_wear_all(2) | has_max_level("Warrior", 14) & can_wear_all(3),
        "DM200" : has_max_level("Warrior", 16) & can_wear_all(3) & can_upgrade(1),
        "Ghoul" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Elemental" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Warlock" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Monk" : has_max_level("Warrior", 22) & can_wear_all(4) & can_upgrade(8),
        "Golem": has_max_level("Warrior", 23) & can_wear_all(4) & can_upgrade(10),
        "Ripper Demon" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Succubus" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Eye" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Scorpio" : has_max_level("Warrior", 28) & can_wear_all(4) & can_upgrade(12)
    },
    "Mage" : {
        "Rat" : True_(),
        "Snake" : True_(),
        "Gnoll" : has_max_level("Warrior", 2),
        "Swarm" : has_max_level("Warrior", 2),
        "Crab" : has_max_level("Warrior", 3) | ( has_max_level("Warrior", 2) | can_wear_armor(1) ),
        "Slime" : has_max_level("Warrior", 4) & ( has_max_level("Warrior", 2) | can_wear_all(1) ),
        "Skeleton" : has_max_level("Warrior", 6) & can_wear_all(1),
        "Thief" : has_max_level("Warrior", 6) & can_wear_all(1),
        "DM100" : has_max_level("Warrior", 6) & can_wear_all(1),
        "Guard" : has_max_level("Warrior", 8) & can_wear_all(2),
        "Necromancer" : has_max_level("Warrior", 9) & can_wear_all(2),
        "Bat" : has_max_level("Warrior", 13) & can_wear_all(2),
        "Brute" : has_max_level("Warrior", 13) & can_wear_all(2),
        "Shaman" : has_max_level("Warrior", 12) & can_wear_all(2),
        "Spinner" : has_max_level("Warrior", 15) & can_wear_all(2) | has_max_level("Warrior", 14) & can_wear_all(3),
        "DM200" : has_max_level("Warrior", 16) & can_wear_all(3) & can_upgrade(1),
        "Ghoul" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Elemental" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Warlock" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Monk" : has_max_level("Warrior", 22) & can_wear_all(4) & can_upgrade(8),
        "Golem": has_max_level("Warrior", 23) & can_wear_all(4) & can_upgrade(10),
        "Ripper Demon" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Succubus" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Eye" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Scorpio" : has_max_level("Warrior", 28) & can_wear_all(4) & can_upgrade(12)
    },
    "Rogue" : {
        "Rat" : True_(),
        "Snake" : True_(),
        "Gnoll" : has_max_level("Warrior", 2),
        "Swarm" : has_max_level("Warrior", 2),
        "Crab" : has_max_level("Warrior", 3) | ( has_max_level("Warrior", 2) | can_wear_armor(1) ),
        "Slime" : has_max_level("Warrior", 4) & ( has_max_level("Warrior", 2) | can_wear_all(1) ),
        "Skeleton" : has_max_level("Warrior", 6) & can_wear_all(1),
        "Thief" : has_max_level("Warrior", 6) & can_wear_all(1),
        "DM100" : has_max_level("Warrior", 6) & can_wear_all(1),
        "Guard" : has_max_level("Warrior", 8) & can_wear_all(2),
        "Necromancer" : has_max_level("Warrior", 9) & can_wear_all(2),
        "Bat" : has_max_level("Warrior", 13) & can_wear_all(2),
        "Brute" : has_max_level("Warrior", 13) & can_wear_all(2),
        "Shaman" : has_max_level("Warrior", 12) & can_wear_all(2),
        "Spinner" : has_max_level("Warrior", 15) & can_wear_all(2) | has_max_level("Warrior", 14) & can_wear_all(3),
        "DM200" : has_max_level("Warrior", 16) & can_wear_all(3) & can_upgrade(1),
        "Ghoul" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Elemental" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Warlock" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Monk" : has_max_level("Warrior", 22) & can_wear_all(4) & can_upgrade(8),
        "Golem": has_max_level("Warrior", 23) & can_wear_all(4) & can_upgrade(10),
        "Ripper Demon" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Succubus" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Eye" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Scorpio" : has_max_level("Warrior", 28) & can_wear_all(4) & can_upgrade(12)
    },
    "Huntress" : {
        "Rat" : True_(),
        "Snake" : True_(),
        "Gnoll" : has_max_level("Warrior", 2),
        "Swarm" : has_max_level("Warrior", 2),
        "Crab" : has_max_level("Warrior", 3) | ( has_max_level("Warrior", 2) | can_wear_armor(1) ),
        "Slime" : has_max_level("Warrior", 4) & ( has_max_level("Warrior", 2) | can_wear_all(1) ),
        "Skeleton" : has_max_level("Warrior", 6) & can_wear_all(1),
        "Thief" : has_max_level("Warrior", 6) & can_wear_all(1),
        "DM100" : has_max_level("Warrior", 6) & can_wear_all(1),
        "Guard" : has_max_level("Warrior", 8) & can_wear_all(2),
        "Necromancer" : has_max_level("Warrior", 9) & can_wear_all(2),
        "Bat" : has_max_level("Warrior", 13) & can_wear_all(2),
        "Brute" : has_max_level("Warrior", 13) & can_wear_all(2),
        "Shaman" : has_max_level("Warrior", 12) & can_wear_all(2),
        "Spinner" : has_max_level("Warrior", 15) & can_wear_all(2) | has_max_level("Warrior", 14) & can_wear_all(3),
        "DM200" : has_max_level("Warrior", 16) & can_wear_all(3) & can_upgrade(1),
        "Ghoul" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Elemental" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Warlock" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Monk" : has_max_level("Warrior", 22) & can_wear_all(4) & can_upgrade(8),
        "Golem": has_max_level("Warrior", 23) & can_wear_all(4) & can_upgrade(10),
        "Ripper Demon" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Succubus" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Eye" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Scorpio" : has_max_level("Warrior", 28) & can_wear_all(4) & can_upgrade(12)
    },
    "Duelist" : {
        "Rat" : True_(),
        "Snake" : True_(),
        "Gnoll" : has_max_level("Warrior", 2),
        "Swarm" : has_max_level("Warrior", 2),
        "Crab" : has_max_level("Warrior", 3) | ( has_max_level("Warrior", 2) | can_wear_armor(1) ),
        "Slime" : has_max_level("Warrior", 4) & ( has_max_level("Warrior", 2) | can_wear_all(1) ),
        "Skeleton" : has_max_level("Warrior", 6) & can_wear_all(1),
        "Thief" : has_max_level("Warrior", 6) & can_wear_all(1),
        "DM100" : has_max_level("Warrior", 6) & can_wear_all(1),
        "Guard" : has_max_level("Warrior", 8) & can_wear_all(2),
        "Necromancer" : has_max_level("Warrior", 9) & can_wear_all(2),
        "Bat" : has_max_level("Warrior", 13) & can_wear_all(2),
        "Brute" : has_max_level("Warrior", 13) & can_wear_all(2),
        "Shaman" : has_max_level("Warrior", 12) & can_wear_all(2),
        "Spinner" : has_max_level("Warrior", 15) & can_wear_all(2) | has_max_level("Warrior", 14) & can_wear_all(3),
        "DM200" : has_max_level("Warrior", 16) & can_wear_all(3) & can_upgrade(1),
        "Ghoul" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Elemental" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Warlock" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Monk" : has_max_level("Warrior", 22) & can_wear_all(4) & can_upgrade(8),
        "Golem": has_max_level("Warrior", 23) & can_wear_all(4) & can_upgrade(10),
        "Ripper Demon" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Succubus" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Eye" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Scorpio" : has_max_level("Warrior", 28) & can_wear_all(4) & can_upgrade(12)
    },
    "Cleric" : {
        "Rat" : True_(),
        "Snake" : True_(),
        "Gnoll" : has_max_level("Warrior", 2),
        "Swarm" : has_max_level("Warrior", 2),
        "Crab" : has_max_level("Warrior", 3) | ( has_max_level("Warrior", 2) | can_wear_armor(1) ),
        "Slime" : has_max_level("Warrior", 4) & ( has_max_level("Warrior", 2) | can_wear_all(1) ),
        "Skeleton" : has_max_level("Warrior", 6) & can_wear_all(1),
        "Thief" : has_max_level("Warrior", 6) & can_wear_all(1),
        "DM100" : has_max_level("Warrior", 6) & can_wear_all(1),
        "Guard" : has_max_level("Warrior", 8) & can_wear_all(2),
        "Necromancer" : has_max_level("Warrior", 9) & can_wear_all(2),
        "Bat" : has_max_level("Warrior", 13) & can_wear_all(2),
        "Brute" : has_max_level("Warrior", 13) & can_wear_all(2),
        "Shaman" : has_max_level("Warrior", 12) & can_wear_all(2),
        "Spinner" : has_max_level("Warrior", 15) & can_wear_all(2) | has_max_level("Warrior", 14) & can_wear_all(3),
        "DM200" : has_max_level("Warrior", 16) & can_wear_all(3) & can_upgrade(1),
        "Ghoul" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Elemental" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Warlock" : has_max_level("Warrior", 21) & (can_wear_all(3) & can_upgrade(9) | can_wear_all(4) & can_upgrade(6)),
        "Monk" : has_max_level("Warrior", 22) & can_wear_all(4) & can_upgrade(8),
        "Golem": has_max_level("Warrior", 23) & can_wear_all(4) & can_upgrade(10),
        "Ripper Demon" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Succubus" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Eye" : has_max_level("Warrior", 26) & can_wear_all(4) & can_upgrade(12),
        "Scorpio" : has_max_level("Warrior", 28) & can_wear_all(4) & can_upgrade(12)
    }
}

BOSS_RULES: dict[str, dict[str, Rule]] = {
    "Warrior" : {
        "Goo" : has_max_level("Warrior", 5) & can_wear_all(1),
        "Tengu" : has_max_level("Warrior", 11) & can_wear_all(2),
        "DM300" : has_max_level("Warrior", 20) & can_wear_all(3) & can_upgrade(6),
        "Dwarf King" : has_max_level("Warrior", 25) & can_wear_all(4) & can_upgrade(12),
        "Yog Dzewa" : has_max_level("Warrior", 30) & can_wear_all(4) & can_upgrade(12)
    },
    "Mage" : {
        "Goo" : has_max_level("Warrior", 5) & can_wear_all(1),
        "Tengu" : has_max_level("Warrior", 11) & can_wear_all(2),
        "DM300" : has_max_level("Warrior", 20) & can_wear_all(3) & can_upgrade(6),
        "Dwarf King" : has_max_level("Warrior", 25) & can_wear_all(4) & can_upgrade(12),
        "Yog Dzewa" : has_max_level("Warrior", 30) & can_wear_all(4) & can_upgrade(12)
    },
    "Rogue" : {
        "Goo" : has_max_level("Warrior", 5) & can_wear_all(1),
        "Tengu" : has_max_level("Warrior", 11) & can_wear_all(2),
        "DM300" : has_max_level("Warrior", 20) & can_wear_all(3) & can_upgrade(6),
        "Dwarf King" : has_max_level("Warrior", 25) & can_wear_all(4) & can_upgrade(12),
        "Yog Dzewa" : has_max_level("Warrior", 30) & can_wear_all(4) & can_upgrade(12)
    },
    "Huntress" : {
        "Goo" : has_max_level("Warrior", 5) & can_wear_all(1),
        "Tengu" : has_max_level("Warrior", 11) & can_wear_all(2),
        "DM300" : has_max_level("Warrior", 20) & can_wear_all(3) & can_upgrade(6),
        "Dwarf King" : has_max_level("Warrior", 25) & can_wear_all(4) & can_upgrade(12),
        "Yog Dzewa" : has_max_level("Warrior", 30) & can_wear_all(4) & can_upgrade(12)
    },
    "Duelist" : {
        "Goo" : has_max_level("Warrior", 5) & can_wear_all(1),
        "Tengu" : has_max_level("Warrior", 11) & can_wear_all(2),
        "DM300" : has_max_level("Warrior", 20) & can_wear_all(3) & can_upgrade(6),
        "Dwarf King" : has_max_level("Warrior", 25) & can_wear_all(4) & can_upgrade(12),
        "Yog Dzewa" : has_max_level("Warrior", 30) & can_wear_all(4) & can_upgrade(12)
    },
    "Cleric" : {
        "Goo" : has_max_level("Warrior", 5) & can_wear_all(1),
        "Tengu" : has_max_level("Warrior", 11) & can_wear_all(2),
        "DM300" : has_max_level("Warrior", 20) & can_wear_all(3) & can_upgrade(6),
        "Dwarf King" : has_max_level("Warrior", 25) & can_wear_all(4) & can_upgrade(12),
        "Yog Dzewa" : has_max_level("Warrior", 30) & can_wear_all(4) & can_upgrade(12)
    }
}

FLOOR_RULES: dict[str, list[Rule]] = {
    character : [
        True_(), *[reduce(lambda cur_rule, enemy: cur_rule & can_kill(enemy, character), ENEMIES[floor], True_()) if (floor+1)%5 != 0 else can_defeat_boss(BOSSES[floor], character) for floor in range(25) ]
    ] for character in CHARACTERS
}

print(f"Length={len(FLOOR_RULES["Warrior"])} <-----------------------------")
for rule in FLOOR_RULES["Warrior"]:
    print(f"### {rule} ###")
