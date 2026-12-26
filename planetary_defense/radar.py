from planetary_defense.asteroid import Asteroid, SizeClass

LARGE_DIAMETER_M = 140
MEDIUM_DIAMETER_M = 25
URGENT_HOURS = 72
MAX_THREATS = 5


def find_hazardous(asteroids: list[Asteroid]) -> list[Asteroid]:
    return [asteroid for asteroid in asteroids if asteroid.is_hazardous]


def classify_size(diameter_m: float) -> SizeClass:
    if diameter_m >= LARGE_DIAMETER_M:
        return "large"
    if diameter_m >= MEDIUM_DIAMETER_M:
        return "medium"
    return "small"


def find_size_classes(asteroids: list[Asteroid]) -> set[SizeClass]:
    return {classify_size(asteroid.diameter_m) for asteroid in asteroids}


def map_arrival_hours(asteroids: list[Asteroid]) -> dict[str, float]:
    return {asteroid.name: asteroid.arrival_hours for asteroid in asteroids}


def is_urgent(asteroid: Asteroid) -> bool:
    return asteroid.arrival_hours <= URGENT_HOURS


def find_urgent(asteroids: list[Asteroid]) -> list[Asteroid]:
    return list(filter(is_urgent, asteroids))


def find_next_arrival_hours(asteroids: list[Asteroid]) -> float | None:
    return min([asteroid.arrival_hours for asteroid in asteroids], default=None)


def find_threats(asteroids: list[Asteroid]) -> list[Asteroid]:
    by_arrival = sorted(
        find_hazardous(asteroids), key=lambda asteroid: asteroid.arrival_hours
    )
    return by_arrival[:MAX_THREATS]
