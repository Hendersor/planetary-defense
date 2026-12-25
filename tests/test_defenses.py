import pytest

from planetary_defense.asteroid import SECONDS_PER_HOUR, Asteroid
from planetary_defense.defenses import (
    MISSILE_BASE_CHANCE,
    Defense,
    Impactor,
    Laser,
    Missile,
)

SPEED_KM_S = 1.0


def make_asteroid(
    diameter_m: float = 50.0,
    arrival_hours: float = 100.0,
    speed_km_s: float = SPEED_KM_S,
) -> Asteroid:
    return Asteroid(
        name="Test Rock",
        diameter_m=diameter_m,
        speed_km_s=speed_km_s,
        miss_distance_km=arrival_hours * speed_km_s * SECONDS_PER_HOUR,
        is_hazardous=True,
    )


def test_base_defense_cannot_be_created() -> None:
    with pytest.raises(TypeError, match="abstract"):
        Defense(name="Generic", cost=10)  # type: ignore[abstract]


def test_defense_without_success_chance_cannot_be_created() -> None:
    class Incomplete(Defense):
        pass

    with pytest.raises(TypeError, match="success_chance"):
        Incomplete(name="Incomplete", cost=10)  # type: ignore[abstract]


def test_missile_is_a_defense_with_name_and_cost() -> None:
    missile = Missile(name="Hawk", cost=100, max_diameter_m=50)

    assert isinstance(missile, Defense)
    assert missile.name == "Hawk"
    assert missile.cost == 100


def test_defense_can_be_free() -> None:
    missile = Missile(name="Spare", cost=0, max_diameter_m=50)

    assert missile.cost == 0


def test_cost_cannot_be_changed_after_creation() -> None:
    missile = Missile(name="Hawk", cost=100, max_diameter_m=50)

    with pytest.raises(AttributeError):
        missile.cost = -500  # type: ignore[misc]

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


@pytest.mark.parametrize("hours_needed", [0, -5.0])
def test_laser_hours_needed_must_be_positive(hours_needed: float) -> None:
    with pytest.raises(ValueError, match="Hours needed must be positive"):
        Laser(name="Broken", cost=200, hours_needed=hours_needed)


def test_laser_chance_grows_with_time() -> None:
    laser = Laser(name="Ray", cost=200, hours_needed=300)

    chance = laser.success_chance(make_asteroid(arrival_hours=150))

    assert chance == pytest.approx(0.5)


def test_laser_chance_never_goes_above_one() -> None:
    laser = Laser(name="Ray", cost=200, hours_needed=300)

    assert laser.success_chance(make_asteroid(arrival_hours=600)) == 1.0


@pytest.mark.parametrize("max_speed_km_s", [0, -2.0])
def test_impactor_max_speed_must_be_positive(max_speed_km_s: float) -> None:
    with pytest.raises(ValueError, match="Max speed must be positive"):
        Impactor(name="Broken", cost=150, max_speed_km_s=max_speed_km_s)


def test_impactor_validates_cost_through_the_parent() -> None:
    with pytest.raises(ValueError, match="Cost cannot be negative"):
        Impactor(name="Broken", cost=-1, max_speed_km_s=10)


def test_impactor_has_full_chance_on_slow_asteroids() -> None:
    impactor = Impactor(name="Ram", cost=150, max_speed_km_s=10)

    assert impactor.success_chance(make_asteroid(speed_km_s=5)) == 1.0


def test_impactor_chance_drops_with_faster_asteroids() -> None:
    impactor = Impactor(name="Ram", cost=150, max_speed_km_s=10)

    chance = impactor.success_chance(make_asteroid(speed_km_s=20))

    assert chance == pytest.approx(0.5)


def test_every_defense_answers_the_same_question() -> None:
    defenses: list[Defense] = [
        Missile(name="Hawk", cost=100, max_diameter_m=50),
        Laser(name="Ray", cost=200, hours_needed=300),
        Impactor(name="Ram", cost=150, max_speed_km_s=0.5),
    ]

    chances = [defense.success_chance(make_asteroid()) for defense in defenses]

    assert chances == [
        pytest.approx(MISSILE_BASE_CHANCE),
        pytest.approx(1 / 3),
        pytest.approx(0.5),
    ]
