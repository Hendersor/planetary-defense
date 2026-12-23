from typing import Literal

type SizeClass = Literal["small", "medium", "large"]

SECONDS_PER_HOUR = 3600


class Asteroid:
    def __init__(
        self,
        name: str,
        diameter_m: float,
        speed_km_s: float,
        miss_distance_km: float,
        is_hazardous: bool,
    ) -> None:
        if speed_km_s <= 0:
            raise ValueError(f"Speed must be positive, got {speed_km_s}")
        self.name = name
        self.diameter_m = diameter_m
        self._speed_km_s = speed_km_s
        self._miss_distance_km = miss_distance_km
        self.is_hazardous = is_hazardous
        self._arrival_hours = miss_distance_km / speed_km_s / SECONDS_PER_HOUR

    @property
    def speed_km_s(self) -> float:
        return self._speed_km_s

    @property
    def miss_distance_km(self) -> float:
        return self._miss_distance_km

    @property
    def arrival_hours(self) -> float:
        return self._arrival_hours

    def __str__(self) -> str:
        return f"{self.name} ({self.diameter_m:,.1f} m at {self.speed_km_s:.1f} km/s)"
