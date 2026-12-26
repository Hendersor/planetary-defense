import pytest

from planetary_defense.asteroid import SECONDS_PER_HOUR, Asteroid
from planetary_defense.base import Base
from planetary_defense.defenses import Missile
from planetary_defense.exceptions import InsufficientBudgetError
from planetary_defense.game import is_stopped, play_turn

SPEED_KM_S = 1.0
LOW_ROLL = 0.1
HIGH_ROLL = 0.95


def make_asteroid() -> Asteroid:
    return Asteroid(
        name="Test Rock",
        diameter_m=50,
        speed_km_s=SPEED_KM_S,
        miss_distance_km=100 * SPEED_KM_S * SECONDS_PER_HOUR,
        is_hazardous=True,
    )


def make_missile() -> Missile:
    return Missile(name="Sparrow", cost=100, max_diameter_m=50)


def test_a_roll_under_the_chance_stops_the_asteroid() -> None:
    assert is_stopped(0.7, lambda: 0.3)


def test_a_roll_over_the_chance_misses() -> None:
    assert not is_stopped(0.7, lambda: 0.9)


def test_a_roll_equal_to_the_chance_misses() -> None:
    assert not is_stopped(0.7, lambda: 0.7)


def test_turn_charges_and_reports_a_hit() -> None:
    missile = make_missile()
    base = Base(budget=300, arsenal=[missile])

    chance, stopped = play_turn(base, make_asteroid(), [missile], lambda: LOW_ROLL)

    assert chance == pytest.approx(0.9)
    assert stopped
    assert base.budget == 200


def test_turn_reports_a_miss_with_a_high_roll() -> None:
    missile = make_missile()
    base = Base(budget=300, arsenal=[missile])

    _, stopped = play_turn(base, make_asteroid(), [missile], lambda: HIGH_ROLL)

    assert not stopped


def test_turn_without_defenses_never_stops_the_asteroid() -> None:
    base = Base(budget=300, arsenal=[make_missile()])

    chance, stopped = play_turn(base, make_asteroid(), [], lambda: 0.0)

    assert chance == 0.0
    assert not stopped


def test_turn_over_budget_does_not_roll() -> None:
    missile = make_missile()
    base = Base(budget=50, arsenal=[missile])
    rolls: list[float] = []

    def roll() -> float:
        rolls.append(LOW_ROLL)
        return LOW_ROLL

    with pytest.raises(InsufficientBudgetError):
        play_turn(base, make_asteroid(), [missile], roll)

    assert rolls == []


def test_turn_uses_each_defense_once() -> None:
    missile = make_missile()
    base = Base(budget=300, arsenal=[missile])

    chance, _ = play_turn(base, make_asteroid(), [missile, missile], lambda: LOW_ROLL)

    assert chance == pytest.approx(0.9)
    assert base.budget == 200
