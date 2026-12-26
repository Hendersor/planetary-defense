from pathlib import Path

import pytest

from main import main
from planetary_defense.asteroid import Asteroid
from planetary_defense.exceptions import SourceUnavailableError
from planetary_defense.storage import GameStore


class OfflineSource:
    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    def fetch(self) -> list[Asteroid]:
        assert self.api_key == "TEST_KEY"
        raise SourceUnavailableError("Could not reach NASA")


@pytest.fixture(autouse=True)
def offline(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr("main.NasaSource", OfflineSource)
    monkeypatch.setattr("main.GameStore", lambda: GameStore(tmp_path / "save.json"))
    monkeypatch.setattr("main.nasa_api_key", lambda: "TEST_KEY")


@pytest.fixture
def launch_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("builtins.input", lambda _prompt: "")


@pytest.mark.usefixtures("launch_nothing")
def test_main_prints_the_welcome_message(capsys: pytest.CaptureFixture[str]) -> None:
    main()

    assert "radar online" in capsys.readouterr().out


@pytest.mark.usefixtures("launch_nothing")
def test_main_offers_defenses_only_for_hazardous_asteroids(
    capsys: pytest.CaptureFixture[str],
) -> None:
    main()

    output = capsys.readouterr().out
    defense_section = output.split("Defense options")[1].split("Incoming:")[0]

    assert "2006 XD2" in defense_section
    assert "Pebble" not in defense_section


@pytest.mark.usefixtures("launch_nothing")
def test_main_starts_the_game_with_the_first_threat(
    capsys: pytest.CaptureFixture[str],
) -> None:
    main()

    output = capsys.readouterr().out

    assert "Incoming: Apophis" in output
    assert "Budget: 600" in output
    assert output.rstrip().endswith("Game over")


@pytest.mark.usefixtures("launch_nothing")
def test_main_falls_back_to_sample_asteroids_when_nasa_is_unreachable(
    capsys: pytest.CaptureFixture[str],
) -> None:
    main()

    assert (
        "Could not reach NASA. Using the sample asteroids instead"
        in capsys.readouterr().out
    )
