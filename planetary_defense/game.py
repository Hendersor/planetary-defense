from collections.abc import Callable

from planetary_defense.asteroid import Asteroid
from planetary_defense.base import Base
from planetary_defense.defenses import Defense

type Roll = Callable[[], float]


def is_stopped(chance: float, roll: Roll) -> bool:
    return roll() < chance


def play_turn(
    base: Base, asteroid: Asteroid, defenses: list[Defense], roll: Roll
) -> tuple[float, bool]:
    unique_defenses = list(dict.fromkeys(defenses))
    chance = base.launch(asteroid, *unique_defenses)
    return chance, is_stopped(chance, roll)
