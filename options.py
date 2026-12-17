from dataclasses import dataclass

from Options import PerGameCommonOptions, Choice, Range, Toggle
from worlds.shattered_pixel_dungeon.locations import MAX_SHOP_LOCATIONS
from worlds.shattered_pixel_dungeon.locations import MAX_LOOT_LOCATIONS


class StartingHero(Choice):
    """
    Determines the hero the player will start with
    """
    display_name = "Starting Hero"

    option_warrior = 0
    option_mage = 1
    option_rogue = 2
    option_huntress = 3
    option_duelist = 4
    option_cleric = 6

    default = option_warrior


#Shop Options
class IncludeShopLocations(Choice):
    """
    Determines to what extent AP items (items that send a check when picked up) spawn in dungeon shops

    - Per Region: Includes seperate pools of shop items, each with a size of Total Shop Locations
    - Decremental: Like Per Region, but the size of the pool decreases by Pool Decrease Per Region
    - Single Pool: Includes one pool, that can be drawn from by any shop. The size of the total pool is equal to Total Shop Locations
    - Disable: No locations are avaialbe in the shops
    """
    display_name = "Include Shop Locations"

    option_disable = 0
    option_single_pool = 1
    option_decremental = 2
    option_per_region = 3

    default = 2


class TotalShopLocations(Range):
    """
    The total number of shop locations in the pool
    """
    display_name = "Total Shop Locations"

    range_start = 5
    range_end = MAX_SHOP_LOCATIONS

    default = 10

class ShopPoolDecreasePerRegion(Range):
    """
    Determines by how much the shop pool decrease by per region if Include Shop Locations is set to Decremental
    """

    display_name = "Shop Pool Increase Per Region"

    range_start = 1
    range_end = 10

    default = 2

class MinItemsPerShop(Range):
    """
    The minimum amount of items that will appear in each shop
    """
    display_name = "Min Items Per Shop"

    range_start = 1
    range_end = 5

    default = 2

class MaxItemsPerShop(Range):
    """
    The maximum amount of items that will appear in each shop

    Note: if the max is less than the min, it will silently be raised to the min
    """
    display_name = "Max Items Per Shop"

    range_start = 1
    range_end = 5

    default = 3

#Loot Items
class IncludeRandomLootLocations(Choice):
    """
    Spawn random AP items in the dungeon, that when collected, send a check to the server

    If decremental is picked, the size of the loot item pool decreases per region
    """
    display_name = "Include Random Loot Location"

    option_disable = 0
    option_decremental = 1
    option_enable = 2

    default = 1

class TotalLootLocations(Range):
    """
    The size of the pool of loot locations
    """
    display_name = "Total Loot Locations"

    range_start = 5
    range_end = MAX_LOOT_LOCATIONS

    default = 15

class LootPoolDecreasePerRegion(Range):
    """
    Determines by how much the loot item pool decreases by per region if Include Random Loot Locations is set to Decremental
    """
    display_name = "Loot Pool Decrease Per Region"

    range_start = 1
    range_end = 10

    default = 2


class MinItemsPerRegion(Range):
    """
    The min number of loot items that will spawn in the 4 regular floors in each region
    """
    display_name = "Min Items Per Region"

    range_start = 1
    range_end = 4

    default = 2

class MaxItemsPerRegion(Range):
    """
    The max number of loot items that will spawn in the 4 regular floors in each region

    Note: if the max is less than the min, it will silently be raised to the min
    """
    display_name = "Max Items Per Region"

    range_start = 1
    range_end = 4

    default = 3


@dataclass
class SPDOptions(PerGameCommonOptions):
    starting_hero: StartingHero

    include_shop_locations: IncludeShopLocations
    total_shop_locations: TotalShopLocations
    shop_pool_decrease_per_region: ShopPoolDecreasePerRegion
    min_items_per_shop: MinItemsPerShop
    max_items_per_shop: MaxItemsPerShop

    include_random_loot_locations: IncludeRandomLootLocations
    total_loot_locations: TotalLootLocations
    loot_pool_decrease_per_region: LootPoolDecreasePerRegion
    min_items_per_region: MinItemsPerRegion
    max_items_per_region: MaxItemsPerRegion

def max_shop_locations(options: SPDOptions, region: int) -> int:
    if region == 0:
        return 0

    locs: int = options.total_shop_locations.value

    if options.include_shop_locations == IncludeShopLocations.option_decremental:
        locs -= (region-1) * options.shop_pool_decrease_per_region.value

    return locs

def max_loot_locations(options: SPDOptions, region: int) -> int:
    locs: int = options.total_loot_locations.value

    if options.include_random_loot_locations == IncludeRandomLootLocations.option_decremental:
        locs -= region * options.loot_pool_decrease_per_region.value

    return locs