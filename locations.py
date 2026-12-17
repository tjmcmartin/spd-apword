from typing import NamedTuple, Optional, Final

from BaseClasses import Location

location_start_id: Final[int] = 20000 #id of first location
character_offset: Final[int] = 5000 #id increase for same item between different characters (starting character id = location_start_id + i*character offset)
region_offset: Final[int] = 200 #id increase for each region (used for both loot and shop locations)
level_clears_offset: Final[int] = 500 #id difference from the character starting id to the first level clear id
special_room_offset: Final[int] = 1000 #id difference from the character starting id to the first special room id
locked_room_offset: Final[int] = 1100 #id difference from the character starting id to the first locked room id
loot_item_offset: Final[int] = 2000 #id difference from the character starting id to the first loot item id
shop_offset: Final[int] = 3000 #id difference from the character starting di to the first shop item id
global_shop_offset: Final[int] = 30000 #id difference from the starting id to the first global shop id
#IMPORTANT: if the above change, you will probably have to change checkLocation in APManager.java


CHARACTERS: Final[list[str]] = [
    "Warrior", "Mage",
    "Rogue", "Huntress",
    "Duelist", "Cleric"
]

DUNGEON_REGIONS: Final[list[str]] = [
    "Sewers",
    "Prison",
    "Caves",
    "City",
    "Halls"
]

MAX_LOOT_LOCATIONS: Final[int] = 50

MAX_SHOP_LOCATIONS: Final[int] = 50

BOSSES: Final[dict[int, str]] = {
    4: "Goo",
    9: "Tengu",
    14: "DM300",
    19: "Dwarf King",
    24: "Yog Dzewa"
}

ENEMIES: Final[list[list[str]]] = [
    ["Rat", "Snake"],
    ["Gnoll"],
    ["Swarm", "Crab"],
    ["Slime"],
    [],

    ["Skeleton", "Thief"],
    ["DM100", "Guard"],
    ["Necromancer"],
    [],
    [],

    ["Bat", "Brute", "Shaman"],
    ["Spinner"],
    ["DM200"],
    [],
    [],

    ["Ghoul", "Elemental", "Warlock"],
    ["Monk"],
    ["Golem"],
    [],
    [],

    ["Ripper Demon", "Succubus", "Eye"],
    [],
    ["Scorpio"],
    [],
    [],

    []
]

SPECIAL_ROOMS: Final[list[str]] = [
    "Traps Room",
    "Magical Fire Room",
    "Pool Room",
    "Sentry Room",
    "Storage Room",
    "Toxic Gas Room",
    "Pit Room",
]

LOCKED_ROOMS: Final[list[str]] = [
    "Armory Room",
    "Library Room",
    "Treasury Room"
]


class SPDLocation(Location):
    game = "Shattered Pixel Dungeon"


class SPDLocationData(NamedTuple):
    region: str
    id: Optional[int] = None


def add_to_data_table(data_table: dict[str, int], name: str, id: Optional[int]) -> None:
    if id is not None:
        data_table[name] = id


def generate_location_table() -> dict[str, int]:
    data_table: dict[str, int] = {}

    for i, character in enumerate(CHARACTERS):
        for j, room in enumerate(SPECIAL_ROOMS):
            add_to_data_table(data_table, f"{character} {room}",
                              location_start_id + i * character_offset + special_room_offset + j)

        for j, room in enumerate(LOCKED_ROOMS):
            add_to_data_table(data_table, f"{character} {room}",
                              location_start_id + i * character_offset + locked_room_offset + j)

        floor: int = 0
        enemy_count: int = 0

        for j, area in enumerate(DUNGEON_REGIONS):

            shop_item_count: int = 0
            loot_item_count: int = 0

            if j != 0:
                for loc_num in range(MAX_SHOP_LOCATIONS):
                    add_to_data_table(data_table, f"{character} {area} Shop {loc_num + 1}",
                                      location_start_id + i * character_offset + (j-1) * region_offset + shop_offset + shop_item_count)
                    shop_item_count += 1

            for loc_num in range(MAX_LOOT_LOCATIONS):
                add_to_data_table(data_table, f"{character} {area} Item {loc_num + 1}",
                                  location_start_id + i * character_offset + j * region_offset + loot_item_offset + loot_item_count)
                loot_item_count += 1

            for _ in range(5):

                for enemy in ENEMIES[floor]:
                    add_to_data_table(data_table, f"{character} {enemy} Kill",
                                      location_start_id + i * character_offset + enemy_count)
                    enemy_count += 1

                add_to_data_table(data_table, f"{character} Clear Floor {floor + 1}",
                                  location_start_id + i * character_offset + level_clears_offset + floor)

                floor += 1

    return data_table