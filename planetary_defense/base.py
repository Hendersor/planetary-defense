import math

from planetary_defense.asteroid import Asteroid
from planetary_defense.defenses import Defense
from planetary_defense.exceptions import InsufficientBudgetError
from planetary_defense.validation import require_non_negative


def _total_cost(defenses: tuple[Defense, ...]) -> int:
    return sum(defense.cost for defense in defenses)


class Base:
    def __init__(self, budget: int, arsenal: list[Defense]) -> None:
        require_non_negative("Budget", budget)
        self._budget = budget
        self.arsenal = arsenal

    @property
    def budget(self) -> int:
        return self._budget

    def can_afford(self, *defenses: Defense) -> bool:
        return _total_cost(defenses) <= self._budget

    def launch(self, asteroid: Asteroid, *defenses: Defense) -> float:
        if not self.can_afford(*defenses):
            raise InsufficientBudgetError(_total_cost(defenses), self._budget)
        self._budget -= _total_cost(defenses)
        failure_chance = math.prod(
            (1 - defense.success_chance(asteroid) for defense in defenses), start=1.0
        )
        return 1 - failure_chance
