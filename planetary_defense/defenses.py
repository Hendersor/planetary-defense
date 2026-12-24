from planetary_defense.asteroid import Asteroid

MISSILE_BASE_CHANCE = 0.9
MAX_CHANCE = 1.0


class Defense:
    def __init__(self, name: str, cost: int) -> None:
        if cost < 0:
            raise ValueError(f"Cost cannot be negative, got {cost}")
        self.name = name
        self.cost = cost

    def success_chance(self, asteroid: Asteroid) -> float:
        raise NotImplementedError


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


class Laser(Defense):
    def __init__(self, name: str, cost: int, hours_needed: float) -> None:
        if hours_needed <= 0:
            raise ValueError(f"Hours needed must be positive, got {hours_needed}")
        super().__init__(name, cost)
        self.hours_needed = hours_needed

    def success_chance(self, asteroid: Asteroid) -> float:
        return min(asteroid.arrival_hours / self.hours_needed, MAX_CHANCE)
