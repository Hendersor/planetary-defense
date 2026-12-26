from planetary_defense.asteroid import SECONDS_PER_HOUR, Asteroid

DEFAULT_ARRIVAL_HOURS = 100.0
DEFAULT_SPEED_KM_S = 1.0


def make_asteroid(
    name: str = "Test Rock",
    diameter_m: float = 50.0,
    arrival_hours: float = DEFAULT_ARRIVAL_HOURS,
    speed_km_s: float = DEFAULT_SPEED_KM_S,
) -> Asteroid:
    return Asteroid(
        name=name,
        diameter_m=diameter_m,
        speed_km_s=speed_km_s,
        miss_distance_km=arrival_hours * speed_km_s * SECONDS_PER_HOUR,
        is_hazardous=True,
    )
