import pytest

from main import main


def test_main_prints_the_welcome_message(capsys: pytest.CaptureFixture[str]) -> None:
    main()

    assert "radar online" in capsys.readouterr().out


def test_main_offers_defenses_only_for_hazardous_asteroids(
    capsys: pytest.CaptureFixture[str],
) -> None:
    main()

    defense_section = capsys.readouterr().out.split("Defense options")[1]

    assert "2006 XD2" in defense_section
    assert "Pebble" not in defense_section
