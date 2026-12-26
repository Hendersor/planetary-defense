import json
from pathlib import Path
from typing import Any

from planetary_defense.asteroid import Asteroid, AsteroidData
from planetary_defense.exceptions import SaveFileError
from planetary_defense.validation import require_non_negative

SAVE_FILE_NAME = "savegame.json"
SAVE_VERSION = 1
UNREADABLE_SAVE = "The saved game could not be read"
UNWRITABLE_SAVE = "The game could not be saved"
UNDELETABLE_SAVE = "The saved game could not be removed"
TEMPORARY_SUFFIX = ".tmp"

ASTEROID_FIELDS: dict[str, type | tuple[type, ...]] = {
    "name": str,
    "diameter_m": (int, float),
    "speed_km_s": (int, float),
    "miss_distance_km": (int, float),
    "is_hazardous": bool,
}


class SavedGame:
    def __init__(self, budget: int, threats: list[Asteroid]) -> None:
        self.budget = budget
        self.threats = threats

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, SavedGame):
            return NotImplemented
        return self.budget == other.budget and self.threats == other.threats


def to_json(game: SavedGame) -> str:
    data = {
        "version": SAVE_VERSION,
        "budget": game.budget,
        "threats": [asteroid.to_dict() for asteroid in game.threats],
    }
    return json.dumps(data, indent=2)


def check_type(label: str, value: Any, expected: type | tuple[type, ...]) -> None:
    bool_as_number = isinstance(value, bool) and expected is not bool
    if bool_as_number or not isinstance(value, expected):
        raise TypeError(f"{label} has the wrong type: {value!r}")


def parse_asteroid(raw: Any) -> AsteroidData:
    for field, expected in ASTEROID_FIELDS.items():
        check_type(field, raw[field], expected)
    return {
        "name": raw["name"],
        "diameter_m": float(raw["diameter_m"]),
        "speed_km_s": float(raw["speed_km_s"]),
        "miss_distance_km": float(raw["miss_distance_km"]),
        "is_hazardous": raw["is_hazardous"],
    }


def from_json(text: str) -> SavedGame:
    try:
        data = json.loads(text)
        check_type("version", data["version"], int)
        if data["version"] != SAVE_VERSION:
            raise ValueError(f"Unknown save version {data['version']!r}")
        check_type("budget", data["budget"], int)
        require_non_negative("Budget", data["budget"])
        check_type("threats", data["threats"], list)
        threats = [Asteroid.from_dict(parse_asteroid(raw)) for raw in data["threats"]]
    except (KeyError, TypeError, ValueError, OverflowError, RecursionError) as error:
        raise SaveFileError(UNREADABLE_SAVE) from error
    return SavedGame(data["budget"], threats)


class GameStore:
    def __init__(self, path: Path) -> None:
        self._path = path

    def save(self, game: SavedGame) -> None:
        temporary = self._path.with_name(self._path.name + TEMPORARY_SUFFIX)
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            temporary.write_text(to_json(game), encoding="utf-8")
            temporary.replace(self._path)
        except OSError as error:
            raise SaveFileError(UNWRITABLE_SAVE) from error

    def load(self) -> SavedGame | None:
        try:
            text = self._path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return None
        except (OSError, UnicodeDecodeError) as error:
            raise SaveFileError(UNREADABLE_SAVE) from error
        return from_json(text)

    def delete(self) -> None:
        try:
            self._path.unlink(missing_ok=True)
        except OSError as error:
            raise SaveFileError(UNDELETABLE_SAVE) from error
