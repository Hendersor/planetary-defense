from planetary_defense.asteroid import Asteroid


def format_asteroid(asteroid: Asteroid) -> str:
    return f"{asteroid['name']}: {asteroid['diameter_m']} m"
