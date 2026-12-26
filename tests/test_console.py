from collections.abc import Iterator

import pytest

from planetary_defense.asteroid import Asteroid
from planetary_defense.base import Base
from planetary_defense.console import (
    load_asteroids,
    parse_choices,
    play,
    play_threat,
    start,
)
from planetary_defense.defenses import Defense, Missile
from planetary_defense.exceptions import InvalidChoiceError, SourceUnavailableError
from tests.factories import make_asteroid

HIT_ROLL = 0.1
MISS_ROLL = 0.95


def make_arsenal() -> list[Defense]:
    return [
        Missile(name="Sparrow", cost=100, max_diameter_m=50),
        Missile(name="Condor", cost=300, max_diameter_m=50),
    ]


class FixedSource:
    def __init__(self, *asteroids: Asteroid) -> None:
        self.asteroids = list(asteroids)

    def fetch(self) -> list[Asteroid]:
        return self.asteroids


class BrokenSource:
    def fetch(self) -> list[Asteroid]:
        raise SourceUnavailableError("NASA answered with error 429")


def type_answers(monkeypatch: pytest.MonkeyPatch, *answers: str) -> None:
    pending: Iterator[str] = iter(answers)
    monkeypatch.setattr("builtins.input", lambda _prompt: next(pending))


def test_parse_choices_turns_numbers_into_defenses() -> None:
    sparrow, condor = make_arsenal()

    assert parse_choices("2 1", [sparrow, condor]) == [condor, sparrow]


def test_parse_choices_with_no_text_launches_nothing() -> None:
    assert parse_choices("   ", make_arsenal()) == []


@pytest.mark.parametrize(
    "text",
    [
        "abc",
        "0",
        "3",
        "-1",
        "1.5",
        "²",
        "01",
        pytest.param("9" * 5000, id="huge-number"),
    ],
)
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


@pytest.mark.parametrize("quit_signal", [EOFError, KeyboardInterrupt])
def test_start_says_goodbye_when_the_player_quits(
    quit_signal: type[BaseException],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def no_more_input(_prompt: str) -> str:
        raise quit_signal

    monkeypatch.setattr("builtins.input", no_more_input)

    start(FixedSource(make_asteroid()), FixedSource(), make_arsenal(), 300)

    output = capsys.readouterr().out
    assert output.rstrip().endswith("Mission aborted")
    assert "Game over" not in output


def test_play_without_threats_says_earth_is_safe(
    capsys: pytest.CaptureFixture[str],
) -> None:
    play(Base(budget=300, arsenal=make_arsenal()), [], lambda: HIT_ROLL)

    output = capsys.readouterr().out
    assert "No hazardous asteroids on the radar" in output
    assert "Earth is safe. Budget left" not in output


def test_load_asteroids_uses_the_main_source_when_it_answers() -> None:
    real = make_asteroid("Real")

    assert load_asteroids(FixedSource(real), FixedSource()) == [real]


def test_load_asteroids_falls_back_and_says_why(
    capsys: pytest.CaptureFixture[str],
) -> None:
    sample = make_asteroid("Sample")

    assert load_asteroids(BrokenSource(), FixedSource(sample)) == [sample]
    assert (
        "NASA answered with error 429. Using the sample asteroids instead"
        in capsys.readouterr().out
    )


def test_start_quits_quietly_while_looking_for_asteroids(
    capsys: pytest.CaptureFixture[str],
) -> None:
    class SlowSource:
        def fetch(self) -> list[Asteroid]:
            raise KeyboardInterrupt

    start(SlowSource(), FixedSource(make_asteroid()), make_arsenal(), 300)

    output = capsys.readouterr().out
    assert output.rstrip().endswith("Mission aborted")
    assert "radar online" not in output


def test_start_shows_the_report_and_plays_the_threats(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    type_answers(monkeypatch, "1")

    start(
        FixedSource(make_asteroid("Only")),
        FixedSource(),
        make_arsenal(),
        300,
        lambda: HIT_ROLL,
    )

    output = capsys.readouterr().out
    assert "radar online" in output
    assert "Incoming: Only" in output
    assert "Earth is safe. Budget left: 200" in output
