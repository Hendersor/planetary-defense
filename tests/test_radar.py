from planetary_defense.asteroid import Asteroid
from planetary_defense.radar import (
    find_hazardous,
    find_size_classes,
    map_arrival_hours,
)

BIG_ROCK: Asteroid = {
    "name": "Big Rock",
    "diameter_m": 300.0,
    "speed_km_s": 10.0,
    "miss_distance_km": 72_000,
    "is_hazardous": True,
}
SMALL_ROCK: Asteroid = {
    "name": "Small Rock",
    "diameter_m": 5.0,
    "speed_km_s": 10.0,
    "miss_distance_km": 36_000,
    "is_hazardous": False,
}


def test_find_hazardous_keeps_only_dangerous_asteroids() -> None:
    assert find_hazardous([BIG_ROCK, SMALL_ROCK]) == [BIG_ROCK]


def test_find_size_classes_has_no_duplicates() -> None:
    assert find_size_classes([BIG_ROCK, BIG_ROCK, SMALL_ROCK]) == {"large", "small"}


def test_map_arrival_hours_uses_distance_and_speed() -> None:
    assert map_arrival_hours([BIG_ROCK, SMALL_ROCK]) == {
        "Big Rock": 2.0,
        "Small Rock": 1.0,
    }
