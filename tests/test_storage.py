import json
from pathlib import Path
from typing import Any

import pytest

from planetary_defense.asteroid import AsteroidData
from planetary_defense.exceptions import SaveFileError
from planetary_defense.storage import (
    ASTEROID_FIELDS,
    SAVE_VERSION,
    GameStore,
    SavedGame,
    from_json,
    to_json,
)
from tests.factories import make_asteroid


def make_game() -> SavedGame:
    return SavedGame(
        budget=450,
        threats=[make_asteroid("First", arrival_hours=5), make_asteroid("Second")],
    )


FIRST = make_game().threats[0].to_dict()


def make_data(**changes: Any) -> dict[str, Any]:
    data: dict[str, Any] = json.loads(to_json(make_game()))
    data.update(changes)
    return data


def test_a_game_survives_the_round_trip_to_json() -> None:
    assert from_json(to_json(make_game())) == make_game()


def test_json_keeps_the_version_budget_and_threats() -> None:
    data = json.loads(to_json(make_game()))

    assert data["version"] == SAVE_VERSION
    assert data["budget"] == 450
    assert [threat["name"] for threat in data["threats"]] == ["First", "Second"]


@pytest.mark.parametrize(
    "data",
    [
        make_data(version=SAVE_VERSION + 1),
        make_data(budget="450"),
        make_data(budget=True),
        make_data(budget=-1),
        make_data(threats=[{"name": "Broken"}]),
        make_data(threats=[{**FIRST, "speed_km_s": "9"}]),
        make_data(threats=[{**FIRST, "speed_km_s": 0}]),
        make_data(threats=[{**FIRST, "is_hazardous": 1}]),
        make_data(threats="none"),
        make_data(threats={}),
        make_data(threats=""),
        make_data(version=True),
        make_data(budget=10**400),
        make_data(threats=[{**FIRST, "speed_km_s": 10**400}]),
        [],
    ],
)
def test_from_json_rejects_a_damaged_save(data: Any) -> None:
    with pytest.raises(SaveFileError, match="could not be read"):
        from_json(json.dumps(data))


def test_from_json_rejects_text_that_is_not_json() -> None:
    with pytest.raises(SaveFileError):
        from_json("{not json")


def test_store_saves_loads_and_deletes(tmp_path: Path) -> None:
    store = GameStore(tmp_path / "save.json")

    store.save(make_game())
    loaded = store.load()
    store.delete()

    assert loaded == make_game()
    assert store.load() is None


def test_store_without_a_file_has_no_game(tmp_path: Path) -> None:
    store = GameStore(tmp_path / "missing.json")

    assert store.load() is None
    store.delete()


def test_store_reports_a_damaged_file(tmp_path: Path) -> None:
    path = tmp_path / "save.json"
    path.write_text("garbage", encoding="utf-8")

    with pytest.raises(SaveFileError):
        GameStore(path).load()


def test_from_json_rejects_a_deeply_nested_file() -> None:
    with pytest.raises(SaveFileError):
        from_json("[" * 100_000 + "]" * 100_000)


def test_store_reports_a_file_that_is_not_text(tmp_path: Path) -> None:
    path = tmp_path / "save.json"
    path.write_bytes(b"\xff\xfe")

    with pytest.raises(SaveFileError, match="could not be read"):
        GameStore(path).load()


def test_store_reports_a_save_it_cannot_write(tmp_path: Path) -> None:
    blocker = tmp_path / "not-a-folder"
    blocker.write_text("x", encoding="utf-8")
    store = GameStore(blocker / "save.json")

    with pytest.raises(SaveFileError, match="could not be saved"):
        store.save(make_game())


def test_store_leaves_no_temporary_file_behind(tmp_path: Path) -> None:
    GameStore(tmp_path / "save.json").save(make_game())

    assert [path.name for path in tmp_path.iterdir()] == ["save.json"]


def test_store_reports_a_save_it_cannot_remove(tmp_path: Path) -> None:
    folder = tmp_path / "save.json"
    folder.mkdir()
    (folder / "inside").write_text("x", encoding="utf-8")

    with pytest.raises(SaveFileError, match="could not be removed"):
        GameStore(folder).delete()


def test_the_save_checks_every_asteroid_field() -> None:
    assert ASTEROID_FIELDS.keys() == AsteroidData.__annotations__.keys()


def test_saving_creates_the_save_folder(tmp_path: Path) -> None:
    store = GameStore(tmp_path / "saves" / "savegame.json")

    store.save(SavedGame(300, []))

    assert store.load() == SavedGame(300, [])
