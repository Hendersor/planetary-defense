import pytest

from planetary_defense.asteroid import SECONDS_PER_HOUR, Asteroid
from planetary_defense.base import Base
from planetary_defense.defenses import Defense, Laser, Missile
from planetary_defense.exceptions import InsufficientBudgetError

SPEED_KM_S = 1.0
ARRIVAL_HOURS = 100.0


def make_asteroid() -> Asteroid:
    return Asteroid(
        name="Test Rock",
        diameter_m=50,
        speed_km_s=SPEED_KM_S,
        miss_distance_km=ARRIVAL_HOURS * SPEED_KM_S * SECONDS_PER_HOUR,
        is_hazardous=True,
    )


def make_launch_pair() -> tuple[Missile, Laser]:
    in_range_missile = Missile(name="Sparrow", cost=100, max_diameter_m=50)
    half_time_laser = Laser(name="Beam", cost=200, hours_needed=ARRIVAL_HOURS * 2)
    return in_range_missile, half_time_laser


def make_arsenal() -> list[Defense]:
    return [
        Missile(name="Hawk", cost=100, max_diameter_m=50),
        Laser(name="Ray", cost=200, hours_needed=300),
    ]


def test_base_keeps_its_budget_and_arsenal() -> None:
    arsenal = make_arsenal()

    base = Base(budget=150, arsenal=arsenal)

    assert base.budget == 150
    assert base.arsenal == arsenal


def test_budget_cannot_be_negative() -> None:
    with pytest.raises(ValueError, match="Budget cannot be negative"):
        Base(budget=-1, arsenal=make_arsenal())


def test_a_base_can_start_with_no_budget() -> None:
    assert Base(budget=0, arsenal=make_arsenal()).budget == 0


def test_base_can_afford_a_defense_within_budget() -> None:
    hawk, _ = make_arsenal()

    assert Base(budget=150, arsenal=[hawk]).can_afford(hawk)


def test_base_can_afford_a_defense_that_costs_exactly_the_budget() -> None:
    hawk, _ = make_arsenal()

    assert Base(budget=100, arsenal=[hawk]).can_afford(hawk)


def test_base_cannot_afford_a_defense_over_budget() -> None:
    _, ray = make_arsenal()

    assert not Base(budget=150, arsenal=[ray]).can_afford(ray)


def test_budget_cannot_be_changed_from_outside() -> None:
    base = Base(budget=150, arsenal=make_arsenal())

    with pytest.raises(AttributeError):
        base.budget = 9999  # type: ignore[misc]

    assert base.budget == 150


def test_base_can_afford_several_defenses_together() -> None:
    hawk, ray = make_arsenal()

    assert Base(budget=300, arsenal=[hawk, ray]).can_afford(hawk, ray)
    assert not Base(budget=299, arsenal=[hawk, ray]).can_afford(hawk, ray)


def test_launch_one_defense_charges_it_and_returns_its_chance() -> None:
    missile, laser = make_launch_pair()
    base = Base(budget=300, arsenal=[missile, laser])

    chance = base.launch(make_asteroid(), missile)

    assert chance == pytest.approx(0.9)
    assert base.budget == 200


def test_launch_several_defenses_combines_their_chances() -> None:
    missile, laser = make_launch_pair()
    base = Base(budget=300, arsenal=[missile, laser])

    chance = base.launch(make_asteroid(), missile, laser)

    assert chance == pytest.approx(1 - 0.1 * 0.5)
    assert base.budget == 0


def test_launch_without_defenses_costs_nothing_and_has_no_chance() -> None:
    base = Base(budget=300, arsenal=list(make_launch_pair()))

    assert base.launch(make_asteroid()) == 0.0
    assert base.budget == 300


def test_launch_over_budget_is_refused_without_charging() -> None:
    missile, laser = make_launch_pair()
    base = Base(budget=250, arsenal=[missile, laser])

    with pytest.raises(InsufficientBudgetError) as caught:
        base.launch(make_asteroid(), missile, laser)

    assert caught.value.needed == 300
    assert caught.value.available == 250
    assert base.budget == 250
