from planetary_defense.asteroid import Asteroid

LARGE_DIAMETER_M = 140
MEDIUM_DIAMETER_M = 25
SECONDS_PER_HOUR = 3600


def find_hazardous(asteroids: list[Asteroid]) -> list[Asteroid]:
    return [asteroid for asteroid in asteroids if asteroid["is_hazardous"]]


def classify_size(diameter_m: float) -> str:
    if diameter_m >= LARGE_DIAMETER_M:
        return "large"
    if diameter_m >= MEDIUM_DIAMETER_M:
        return "medium"
    return "small"


def find_size_classes(asteroids: list[Asteroid]) -> set[str]:
    return {classify_size(asteroid["diameter_m"]) for asteroid in asteroids}


def calculate_arrival_hours(asteroid: Asteroid) -> float:
    seconds = asteroid["miss_distance_km"] / asteroid["speed_km_s"]
    return seconds / SECONDS_PER_HOUR


def map_arrival_hours(asteroids: list[Asteroid]) -> dict[str, float]:
    return {
        asteroid["name"]: calculate_arrival_hours(asteroid) for asteroid in asteroids
    }
