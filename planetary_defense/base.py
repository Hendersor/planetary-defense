from planetary_defense.defenses import Defense
from planetary_defense.validation import require_non_negative


class Base:
    def __init__(self, budget: int, arsenal: list[Defense]) -> None:
        require_non_negative("Budget", budget)
        self.budget = budget
        self.arsenal = arsenal

    def can_afford(self, defense: Defense) -> bool:
        return defense.cost <= self.budget
