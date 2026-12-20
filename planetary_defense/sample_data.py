from planetary_defense.asteroid import Asteroid

SAMPLE_ASTEROIDS: list[Asteroid] = [
    {
        "name": "2006 XD2",
        "diameter_m": 356.5,
        "speed_km_s": 17.5,
        "miss_distance_km": 25_866_618,
        "is_hazardous": True,
    },
    {
        "name": "Pebble",
        "diameter_m": 12.4,
        "speed_km_s": 8.1,
        "miss_distance_km": 1_250_000,
        "is_hazardous": False,
    },
]
