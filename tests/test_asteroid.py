import pytest

from planetary_defense.asteroid import Asteroid


def make_asteroid(speed_km_s: float, miss_distance_km: float = 72_000) -> Asteroid:
    return Asteroid(
        name="Big Rock",
        diameter_m=1234.56,
        speed_km_s=speed_km_s,
        miss_distance_km=miss_distance_km,
        is_hazardous=True,
    )


def test_str_shows_name_size_and_speed() -> None:
    asteroid = make_asteroid(speed_km_s=10.04)

    assert str(asteroid) == "Big Rock (1,234.6 m at 10.0 km/s)"


def test_arrival_hours_uses_distance_and_speed() -> None:
    asteroid = make_asteroid(speed_km_s=10.0, miss_distance_km=72_000)

    assert asteroid.arrival_hours == 2.0


@pytest.mark.parametrize("speed_km_s", [0, -5.0])
def test_speed_must_be_positive(speed_km_s: float) -> None:
    with pytest.raises(ValueError, match="Speed must be positive"):
        make_asteroid(speed_km_s=speed_km_s)


@pytest.mark.parametrize(
    "attribute", ["speed_km_s", "miss_distance_km", "arrival_hours"]
)
def test_values_behind_arrival_hours_are_read_only(attribute: str) -> None:
    asteroid = make_asteroid(speed_km_s=10.0)

    with pytest.raises(AttributeError):
        setattr(asteroid, attribute, 0)
