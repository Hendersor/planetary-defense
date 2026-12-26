from pathlib import Path

import pytest

from main import main
from planetary_defense.asteroid import Asteroid
from planetary_defense.exceptions import SourceUnavailableError


class OfflineSource:
    def __init__(self, api_key: str, feed_url: str) -> None:
        self.api_key = api_key
        self.feed_url = feed_url

    def fetch(self) -> list[Asteroid]:
        assert self.api_key == "TEST_KEY"
        assert self.feed_url == "http://fake-nasa/feed"
        raise SourceUnavailableError("Could not reach NASA")


@pytest.fixture(autouse=True)
def offline(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr("main.NasaSource", OfflineSource)
    monkeypatch.setattr("main.save_folder", lambda: tmp_path)
    monkeypatch.setattr("main.nasa_api_key", lambda: "TEST_KEY")
    monkeypatch.setattr("main.nasa_feed_url", lambda: "http://fake-nasa/feed")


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
