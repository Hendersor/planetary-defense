from collections.abc import Callable
from datetime import date, timedelta
from typing import Any

import httpx

from planetary_defense.asteroid import Asteroid, AsteroidData
from planetary_defense.exceptions import SourceUnavailableError

DAYS_AHEAD = 6
TIMEOUT_S = 10.0
UNEXPECTED_ANSWER = "NASA sent an unexpected answer"

type Today = Callable[[], date]


def clean_name(name: str) -> str:
    if name.startswith("(") and name.endswith(")"):
        return name[1:-1]
    return name


def parse_neo(neo: dict[str, Any]) -> AsteroidData:
    meters = neo["estimated_diameter"]["meters"]
    approach = neo["close_approach_data"][0]
    name = neo["name"]
    if not isinstance(name, str):
        raise TypeError(f"Name must be text, got {name!r}")
    is_hazardous = neo["is_potentially_hazardous_asteroid"]
    if not isinstance(is_hazardous, bool):
        raise TypeError(f"Hazard flag must be true or false, got {is_hazardous!r}")
    smallest = float(meters["estimated_diameter_min"])
    largest = float(meters["estimated_diameter_max"])
    return {
        "name": clean_name(name),
        "diameter_m": (smallest + largest) / 2,
        "speed_km_s": float(approach["relative_velocity"]["kilometers_per_second"]),
        "miss_distance_km": float(approach["miss_distance"]["kilometers"]),
        "is_hazardous": is_hazardous,
    }


def to_asteroid(neo: Any) -> Asteroid | None:
    try:
        return Asteroid.from_dict(parse_neo(neo))
    except KeyError, IndexError, TypeError, ValueError:
        return None


def parse_feed(payload: Any) -> list[Asteroid]:
    try:
        days = payload["near_earth_objects"].values()
        neos = [neo for day in days for neo in day]
    except (KeyError, TypeError, AttributeError) as error:
        raise SourceUnavailableError(UNEXPECTED_ANSWER) from error
    asteroids = [to_asteroid(neo) for neo in neos]
    usable = [asteroid for asteroid in asteroids if asteroid is not None]
    if neos and not usable:
        raise SourceUnavailableError("NASA sent no asteroid the game can use")
    return usable


class NasaSource:
    def __init__(
        self,
        api_key: str,
        feed_url: str,
        today: Today = date.today,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._api_key = api_key
        self._feed_url = feed_url
        self._today = today
        self._transport = transport

    def fetch(self) -> list[Asteroid]:
        start = self._today()
        end = start + timedelta(days=DAYS_AHEAD)
        payload = self._get(start_date=start.isoformat(), end_date=end.isoformat())
        return parse_feed(payload)

    def _get(self, **params: str) -> Any:
        try:
            with httpx.Client(transport=self._transport, timeout=TIMEOUT_S) as client:
                response = client.get(
                    self._feed_url, params={**params, "api_key": self._api_key}
                )
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as error:
            status = error.response.status_code
            raise SourceUnavailableError(f"NASA answered with error {status}") from None
        except httpx.HTTPError, httpx.InvalidURL:
            raise SourceUnavailableError("Could not reach NASA") from None
        except ValueError as error:
            raise SourceUnavailableError(UNEXPECTED_ANSWER) from error
