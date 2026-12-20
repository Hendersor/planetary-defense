from planetary_defense.asteroid import Asteroid, SizeClass

LARGE_DIAMETER_M = 140
MEDIUM_DIAMETER_M = 25
SECONDS_PER_HOUR = 3600
URGENT_HOURS = 72


def find_hazardous(asteroids: list[Asteroid]) -> list[Asteroid]:
    return [asteroid for asteroid in asteroids if asteroid["is_hazardous"]]


def classify_size(diameter_m: float) -> SizeClass:
    if diameter_m >= LARGE_DIAMETER_M:
        return "large"
    if diameter_m >= MEDIUM_DIAMETER_M:
        return "medium"
    return "small"


def find_size_classes(asteroids: list[Asteroid]) -> set[SizeClass]:
    return {classify_size(asteroid["diameter_m"]) for asteroid in asteroids}


def calculate_arrival_hours(asteroid: Asteroid) -> float:
    seconds = asteroid["miss_distance_km"] / asteroid["speed_km_s"]
    return seconds / SECONDS_PER_HOUR


def map_arrival_hours(asteroids: list[Asteroid]) -> dict[str, float]:
    return {
        asteroid["name"]: calculate_arrival_hours(asteroid) for asteroid in asteroids
    }


def is_urgent(asteroid: Asteroid) -> bool:
    return calculate_arrival_hours(asteroid) <= URGENT_HOURS


def find_urgent(asteroids: list[Asteroid]) -> list[Asteroid]:
    return list(filter(is_urgent, asteroids))


def find_next_arrival_hours(asteroids: list[Asteroid]) -> float | None:
    return min(map(calculate_arrival_hours, asteroids), default=None)
