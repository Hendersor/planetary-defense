import pytest

from planetary_defense.asteroid import SECONDS_PER_HOUR, Asteroid
from planetary_defense.radar import (
    MAX_THREATS,
    URGENT_HOURS,
    classify_size,
    find_hazardous,
    find_next_arrival_hours,
    find_size_classes,
    find_threats,
    find_urgent,
    map_arrival_hours,
)
from tests.factories import make_asteroid

BIG_ROCK = Asteroid(
    name="Big Rock",
    diameter_m=300.0,
    speed_km_s=10.0,
    miss_distance_km=72_000,
    is_hazardous=True,
)
SMALL_ROCK = Asteroid(
    name="Small Rock",
    diameter_m=5.0,
    speed_km_s=10.0,
    miss_distance_km=36_000,
    is_hazardous=False,
)


def test_find_hazardous_keeps_only_dangerous_asteroids() -> None:
    assert find_hazardous([BIG_ROCK, SMALL_ROCK]) == [BIG_ROCK]


def test_classify_size_at_the_limits() -> None:
    assert classify_size(24.9) == "small"
    assert classify_size(25) == "medium"
    assert classify_size(139.9) == "medium"
    assert classify_size(140) == "large"


def test_find_size_classes_has_no_duplicates() -> None:
    assert find_size_classes([BIG_ROCK, BIG_ROCK, SMALL_ROCK]) == {"large", "small"}


def test_map_arrival_hours_uses_distance_and_speed() -> None:
    assert map_arrival_hours([BIG_ROCK, SMALL_ROCK]) == {
        "Big Rock": 2.0,
        "Small Rock": 1.0,
    }


def test_find_urgent_keeps_only_asteroids_arriving_soon() -> None:
    far_rock = Asteroid(
        name="Far Rock",
        diameter_m=300.0,
        speed_km_s=10.0,
        miss_distance_km=36_000_000,
        is_hazardous=True,
    )

    assert find_urgent([far_rock, SMALL_ROCK]) == [SMALL_ROCK]


def test_find_urgent_includes_an_asteroid_arriving_at_the_limit() -> None:
    at_the_limit = Asteroid(
        name="Limit Rock",
        diameter_m=50.0,
        speed_km_s=1.0,
        miss_distance_km=URGENT_HOURS * SECONDS_PER_HOUR,
        is_hazardous=False,
    )

    assert find_urgent([at_the_limit]) == [at_the_limit]


def test_find_next_arrival_hours_returns_the_soonest() -> None:
    assert find_next_arrival_hours([BIG_ROCK, SMALL_ROCK]) == 1.0


def test_find_next_arrival_hours_without_asteroids_is_none() -> None:
    assert find_next_arrival_hours([]) is None


def test_find_threats_keeps_hazardous_ones_by_arrival() -> None:
    late_rock = Asteroid(
        name="Late Rock",
        diameter_m=200.0,
        speed_km_s=10.0,
        miss_distance_km=720_000,
        is_hazardous=True,
    )

    assert find_threats([late_rock, SMALL_ROCK, BIG_ROCK]) == [BIG_ROCK, late_rock]


def test_find_threats_does_not_change_the_original_list() -> None:
    asteroids = [SMALL_ROCK, BIG_ROCK]

    find_threats(asteroids)

    assert asteroids == [SMALL_ROCK, BIG_ROCK]


def test_find_threats_keeps_only_the_first_arrivals() -> None:
    rocks = [
        make_asteroid(name=f"Rock {hours}", arrival_hours=hours)
        for hours in range(MAX_THREATS + 2, 0, -1)
    ]

    threats = find_threats(rocks)

    assert [rock.arrival_hours for rock in threats] == pytest.approx(
        list(range(1, MAX_THREATS + 1))
    )
