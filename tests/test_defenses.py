import pytest

from planetary_defense.asteroid import Asteroid
from planetary_defense.defenses import MISSILE_BASE_CHANCE, Defense, Missile


def make_asteroid(diameter_m: float) -> Asteroid:
    return Asteroid(
        name="Test Rock",
        diameter_m=diameter_m,
        speed_km_s=10.0,
        miss_distance_km=1_000_000,
        is_hazardous=True,
    )


def test_cost_cannot_be_negative() -> None:
    with pytest.raises(ValueError, match="Cost cannot be negative"):
        Defense(name="Broken", cost=-1)


def test_missile_is_a_defense_with_name_and_cost() -> None:
    missile = Missile(name="Hawk", cost=100, max_diameter_m=50)

    assert isinstance(missile, Defense)
    assert missile.name == "Hawk"
    assert missile.cost == 100


def test_missile_validates_cost_through_the_parent() -> None:
    with pytest.raises(ValueError, match="Cost cannot be negative"):
        Missile(name="Broken", cost=-1, max_diameter_m=50)


@pytest.mark.parametrize("max_diameter_m", [0, -10.0])
def test_missile_max_diameter_must_be_positive(max_diameter_m: float) -> None:
    with pytest.raises(ValueError, match="Max diameter must be positive"):
        Missile(name="Broken", cost=100, max_diameter_m=max_diameter_m)


def test_missile_has_full_chance_within_its_range() -> None:
    missile = Missile(name="Hawk", cost=100, max_diameter_m=50)

    assert missile.success_chance(make_asteroid(diameter_m=50)) == MISSILE_BASE_CHANCE


def test_missile_chance_drops_with_bigger_asteroids() -> None:
    missile = Missile(name="Hawk", cost=100, max_diameter_m=50)

    chance = missile.success_chance(make_asteroid(diameter_m=100))

    assert chance == pytest.approx(MISSILE_BASE_CHANCE / 2)
