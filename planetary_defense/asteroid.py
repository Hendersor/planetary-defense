from typing import Literal

type SizeClass = Literal["small", "medium", "large"]


class Asteroid:
    def __init__(
        self,
        name: str,
        diameter_m: float,
        speed_km_s: float,
        miss_distance_km: float,
        is_hazardous: bool,
    ) -> None:
        self.name = name
        self.diameter_m = diameter_m
        self.speed_km_s = speed_km_s
        self.miss_distance_km = miss_distance_km
        self.is_hazardous = is_hazardous

    def __str__(self) -> str:
        return f"{self.name} ({self.diameter_m:,.1f} m at {self.speed_km_s:.1f} km/s)"
