from planetary_defense.asteroid import Asteroid, AsteroidData
from planetary_defense.defenses import Defense, Impactor, Laser, Missile

SAMPLE_DATA: list[AsteroidData] = [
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

SAMPLE_ASTEROIDS: list[Asteroid] = [Asteroid.from_dict(data) for data in SAMPLE_DATA]

SAMPLE_DEFENSES: list[Defense] = [
    Missile(name="Hawk", cost=100, max_diameter_m=50),
    Missile(name="Titan", cost=300, max_diameter_m=200),
    Laser(name="Ray", cost=200, hours_needed=300),
    Impactor(name="Ram", cost=150, max_speed_km_s=10),
]
