from typing import Literal, TypedDict

type SizeClass = Literal["small", "medium", "large"]

SECONDS_PER_HOUR = 3600


class AsteroidData(TypedDict):
    name: str
    diameter_m: float
    speed_km_s: float
    miss_distance_km: float
    is_hazardous: bool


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
        if miss_distance_km < 0:
            raise ValueError(f"Distance cannot be negative, got {miss_distance_km}")
        self.name = name
        self.diameter_m = diameter_m
        self._speed_km_s = speed_km_s
        self._miss_distance_km = miss_distance_km
        self.is_hazardous = is_hazardous
        self._arrival_hours = miss_distance_km / speed_km_s / SECONDS_PER_HOUR

    @classmethod
    def from_dict(cls, data: AsteroidData) -> Asteroid:
        return cls(
            name=data["name"],
            diameter_m=data["diameter_m"],
            speed_km_s=data["speed_km_s"],
            miss_distance_km=data["miss_distance_km"],
            is_hazardous=data["is_hazardous"],
        )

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
