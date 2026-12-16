from planetary_defense.asteroid import Asteroid
from planetary_defense.display import format_asteroid


def test_format_asteroid_show_name_and_diameter() -> None:
    asteroid: Asteroid = {
        "name": "Test Rock",
        "diameter_m": 50.0,
        "speed_km_s": 10.0,
        "miss_distance_km": 1_000_000,
        "is_hazardous": False,
    }
    result = format_asteroid(asteroid)
    assert result == "Test Rock: 50.0 m"
