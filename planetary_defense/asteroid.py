from typing import Literal, TypedDict

type SizeClass = Literal["small", "medium", "large"]


class Asteroid(TypedDict):
    name: str
    diameter_m: float
    speed_km_s: float
    miss_distance_km: float
    is_hazardous: bool
