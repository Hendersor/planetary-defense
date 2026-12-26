import pytest

from main import main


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
