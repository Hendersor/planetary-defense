import pytest

from planetary_defense.asteroid import Asteroid, AsteroidData
from tests.factories import make_asteroid

PEBBLE_DATA: AsteroidData = {
    "name": "Pebble",
    "diameter_m": 12.4,
    "speed_km_s": 8.1,
    "miss_distance_km": 1_250_000,
    "is_hazardous": False,
}


def make_big_rock(speed_km_s: float, miss_distance_km: float = 72_000) -> Asteroid:
    return Asteroid(
        name="Big Rock",
        diameter_m=1234.56,
        speed_km_s=speed_km_s,
        miss_distance_km=miss_distance_km,
        is_hazardous=True,
    )


def test_str_shows_name_size_and_speed() -> None:
    asteroid = make_big_rock(speed_km_s=10.04)

    assert str(asteroid) == "Big Rock (1,234.6 m at 10.0 km/s)"


def test_arrival_hours_uses_distance_and_speed() -> None:
    asteroid = make_big_rock(speed_km_s=10.0, miss_distance_km=72_000)

    assert asteroid.arrival_hours == 2.0


@pytest.mark.parametrize("speed_km_s", [0, -5.0])
def test_speed_must_be_positive(speed_km_s: float) -> None:
    with pytest.raises(ValueError, match="Speed must be positive"):
        make_big_rock(speed_km_s=speed_km_s)


@pytest.mark.parametrize("diameter_m", [0, -12.4])
def test_diameter_must_be_positive(diameter_m: float) -> None:
    with pytest.raises(ValueError, match="Diameter must be positive"):
        make_asteroid(diameter_m=diameter_m)


def test_distance_cannot_be_negative() -> None:
    with pytest.raises(ValueError, match="Distance cannot be negative"):
        make_big_rock(speed_km_s=10.0, miss_distance_km=-1.0)


def test_zero_distance_means_arrival_now() -> None:
    asteroid = make_big_rock(speed_km_s=10.0, miss_distance_km=0)

    assert asteroid.arrival_hours == 0


@pytest.mark.parametrize(
    "attribute", ["speed_km_s", "miss_distance_km", "arrival_hours"]
)
def test_values_behind_arrival_hours_are_read_only(attribute: str) -> None:
    asteroid = make_big_rock(speed_km_s=10.0)

    with pytest.raises(AttributeError):
        setattr(asteroid, attribute, 0)


def test_from_dict_copies_every_field() -> None:
    asteroid = Asteroid.from_dict(PEBBLE_DATA)

    assert asteroid.name == "Pebble"
    assert asteroid.diameter_m == 12.4
    assert asteroid.speed_km_s == 8.1
    assert asteroid.miss_distance_km == 1_250_000
    assert asteroid.is_hazardous is False


def test_from_dict_applies_the_same_validation() -> None:
    with pytest.raises(ValueError, match="Speed must be positive"):
        Asteroid.from_dict({**PEBBLE_DATA, "speed_km_s": 0})


def test_to_dict_is_the_reverse_of_from_dict() -> None:
    assert Asteroid.from_dict(PEBBLE_DATA).to_dict() == PEBBLE_DATA


def test_asteroids_with_the_same_data_are_equal() -> None:
    assert Asteroid.from_dict(PEBBLE_DATA) == Asteroid.from_dict(PEBBLE_DATA)
    assert Asteroid.from_dict(PEBBLE_DATA) != make_big_rock(speed_km_s=8.1)


def test_an_asteroid_is_not_equal_to_its_dictionary() -> None:
    assert Asteroid.from_dict(PEBBLE_DATA) != PEBBLE_DATA
