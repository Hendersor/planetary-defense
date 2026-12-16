import pytest

from main import main


def test_main_prints_the_welcome_message(capsys: pytest.CaptureFixture[str]) -> None:
    main()

    assert "radar online" in capsys.readouterr().out
