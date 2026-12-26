from collections.abc import Iterator

import pytest

from planetary_defense.asteroid import SECONDS_PER_HOUR, Asteroid
from planetary_defense.base import Base
from planetary_defense.console import parse_choices, play, play_threat
from planetary_defense.defenses import Defense, Missile
from planetary_defense.exceptions import InvalidChoiceError

SPEED_KM_S = 1.0
HIT_ROLL = 0.1
MISS_ROLL = 0.95


def make_asteroid(name: str = "Test Rock") -> Asteroid:
    return Asteroid(
        name=name,
        diameter_m=50,
        speed_km_s=SPEED_KM_S,
        miss_distance_km=100 * SPEED_KM_S * SECONDS_PER_HOUR,
        is_hazardous=True,
    )


def make_arsenal() -> list[Defense]:
    return [
        Missile(name="Sparrow", cost=100, max_diameter_m=50),
        Missile(name="Condor", cost=300, max_diameter_m=50),
    ]


def type_answers(monkeypatch: pytest.MonkeyPatch, *answers: str) -> None:
    pending: Iterator[str] = iter(answers)
    monkeypatch.setattr("builtins.input", lambda _prompt: next(pending))


def test_parse_choices_turns_numbers_into_defenses() -> None:
    sparrow, condor = make_arsenal()

    assert parse_choices("2 1", [sparrow, condor]) == [condor, sparrow]


def test_parse_choices_with_no_text_launches_nothing() -> None:
    assert parse_choices("   ", make_arsenal()) == []


@pytest.mark.parametrize("text", ["abc", "0", "3", "-1", "1.5", "²"])
def test_parse_choices_rejects_what_is_not_on_the_menu(text: str) -> None:
    with pytest.raises(InvalidChoiceError) as caught:
        parse_choices(f"1 {text}", make_arsenal())

    assert caught.value.choice == text


def test_play_threat_asks_again_after_a_game_error(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    base = Base(budget=150, arsenal=make_arsenal())
    type_answers(monkeypatch, "abc", "2", "1")

    stopped = play_threat(base, make_asteroid(), lambda: HIT_ROLL)

    output = capsys.readouterr().out
    assert stopped
    assert "Invalid choice: 'abc'" in output
    assert "Not enough budget: 300 needed, 150 available" in output
    assert "Asteroid stopped" in output
    assert base.budget == 50


def test_play_wins_when_every_threat_is_stopped(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    base = Base(budget=300, arsenal=make_arsenal())
    type_answers(monkeypatch, "1", "1")

    play(base, [make_asteroid("First"), make_asteroid("Second")], lambda: HIT_ROLL)

    assert "Earth is safe. Budget left: 100" in capsys.readouterr().out


def test_play_ends_at_the_first_miss(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    base = Base(budget=300, arsenal=make_arsenal())
    type_answers(monkeypatch, "1")

    play(base, [make_asteroid("First"), make_asteroid("Second")], lambda: MISS_ROLL)

    output = capsys.readouterr().out
    assert output.rstrip().endswith("Game over")
    assert "Incoming: Second" not in output


def test_play_says_goodbye_when_the_input_ends(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def no_more_input(_prompt: str) -> str:
        raise EOFError

    monkeypatch.setattr("builtins.input", no_more_input)

    play(Base(budget=300, arsenal=make_arsenal()), [make_asteroid()], lambda: HIT_ROLL)

    output = capsys.readouterr().out
    assert output.rstrip().endswith("Mission aborted")
    assert "Game over" not in output
