import pytest

from planetary_defense.base import Base
from planetary_defense.defenses import Defense, Laser, Missile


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
