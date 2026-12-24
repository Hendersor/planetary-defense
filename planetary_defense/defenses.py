from planetary_defense.asteroid import Asteroid

MISSILE_BASE_CHANCE = 0.9


class Defense:
    def __init__(self, name: str, cost: int) -> None:
        if cost < 0:
            raise ValueError(f"Cost cannot be negative, got {cost}")
        self.name = name
        self.cost = cost


class Missile(Defense):
    def __init__(self, name: str, cost: int, max_diameter_m: float) -> None:
        if max_diameter_m <= 0:
            raise ValueError(f"Max diameter must be positive, got {max_diameter_m}")
        super().__init__(name, cost)
        self.max_diameter_m = max_diameter_m

    def success_chance(self, asteroid: Asteroid) -> float:
        if asteroid.diameter_m <= self.max_diameter_m:
            return MISSILE_BASE_CHANCE
        return MISSILE_BASE_CHANCE * self.max_diameter_m / asteroid.diameter_m
