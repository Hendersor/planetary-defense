from typing import Literal, TypedDict

from planetary_defense.validation import require_non_negative, require_positive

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
        require_positive("Diameter", diameter_m)
        require_positive("Speed", speed_km_s)
        require_non_negative("Distance", miss_distance_km)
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

    def to_dict(self) -> AsteroidData:
        return {
            "name": self.name,
            "diameter_m": self.diameter_m,
            "speed_km_s": self.speed_km_s,
            "miss_distance_km": self.miss_distance_km,
            "is_hazardous": self.is_hazardous,
        }

    @property
    def speed_km_s(self) -> float:
        return self._speed_km_s

    @property
    def miss_distance_km(self) -> float:
        return self._miss_distance_km

    @property
    def arrival_hours(self) -> float:
        return self._arrival_hours

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Asteroid):
            return NotImplemented
        return self.to_dict() == other.to_dict()

    __hash__ = None  # type: ignore[assignment]

    def __str__(self) -> str:
        return f"{self.name} ({self.diameter_m:,.1f} m at {self.speed_km_s:.1f} km/s)"
