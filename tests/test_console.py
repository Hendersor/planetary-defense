from collections.abc import Iterator
from pathlib import Path

import pytest

from planetary_defense.asteroid import Asteroid
from planetary_defense.base import Base
from planetary_defense.console import (
    load_asteroids,
    offer_saved_game,
    parse_choices,
    play,
    play_threat,
    start,
)
from planetary_defense.defenses import Defense, Missile
from planetary_defense.exceptions import InvalidChoiceError, SourceUnavailableError
from planetary_defense.storage import GameStore, SavedGame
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


@pytest.fixture
def store(tmp_path: Path) -> GameStore:
    return GameStore(tmp_path / "save.json")


class SlowSource:
    def fetch(self) -> list[Asteroid]:
        raise KeyboardInterrupt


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
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    store: GameStore,
) -> None:
    base = Base(budget=300, arsenal=make_arsenal())
    type_answers(monkeypatch, "1", "1")

    threats = [make_asteroid("First"), make_asteroid("Second")]

    play(base, threats, lambda: HIT_ROLL, store)

    assert "Earth is safe. Budget left: 100" in capsys.readouterr().out


def test_play_ends_at_the_first_miss(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    store: GameStore,
) -> None:
    base = Base(budget=300, arsenal=make_arsenal())
    type_answers(monkeypatch, "1")

    threats = [make_asteroid("First"), make_asteroid("Second")]

    play(base, threats, lambda: MISS_ROLL, store)

    output = capsys.readouterr().out
    assert output.rstrip().endswith("Game over")
    assert "Incoming: Second" not in output


@pytest.mark.parametrize("quit_signal", [EOFError, KeyboardInterrupt])
def test_quitting_mid_game_saves_the_budget_and_the_threats_left(
    quit_signal: type[BaseException],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    store: GameStore,
) -> None:
    answers = iter(["1"])

    def answer_then_quit(_prompt: str) -> str:
        for answer in answers:
            return answer
        raise quit_signal

    monkeypatch.setattr("builtins.input", answer_then_quit)
    first, second = make_asteroid("First"), make_asteroid("Second")

    start(
        FixedSource(first, second),
        FixedSource(),
        make_arsenal(),
        300,
        store,
        lambda: HIT_ROLL,
    )

    output = capsys.readouterr().out
    assert "Mission aborted" in output
    assert output.rstrip().endswith("Game saved. Run the game again to continue it")
    assert "Game over" not in output
    assert store.load() == SavedGame(200, [second])


def test_play_without_threats_says_earth_is_safe(
    capsys: pytest.CaptureFixture[str], store: GameStore
) -> None:
    play(Base(budget=300, arsenal=make_arsenal()), [], lambda: HIT_ROLL, store)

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
    capsys: pytest.CaptureFixture[str], store: GameStore
) -> None:
    start(SlowSource(), FixedSource(make_asteroid()), make_arsenal(), 300, store)

    output = capsys.readouterr().out
    assert output.rstrip().endswith("Mission aborted")
    assert "radar online" not in output
    assert store.load() is None


def test_start_shows_the_report_and_plays_the_threats(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    store: GameStore,
) -> None:
    type_answers(monkeypatch, "1")

    start(
        FixedSource(make_asteroid("Only")),
        FixedSource(),
        make_arsenal(),
        300,
        store,
        lambda: HIT_ROLL,
    )

    output = capsys.readouterr().out
    assert "radar online" in output
    assert "Incoming: Only" in output
    assert "Earth is safe. Budget left: 200" in output


def test_start_continues_a_saved_game_without_asking_nasa(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    store: GameStore,
) -> None:
    store.save(SavedGame(250, [make_asteroid("Saved")]))
    type_answers(monkeypatch, "y", "1")

    start(BrokenSource(), FixedSource(), make_arsenal(), 300, store, lambda: HIT_ROLL)

    output = capsys.readouterr().out
    assert "Saved game found: budget 250, threats left: 1" in output
    assert "Looking for asteroids" not in output
    assert "Incoming: Saved" in output
    assert "Earth is safe. Budget left: 150" in output
    assert store.load() is None


def test_start_can_drop_a_saved_game_and_begin_again(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    store: GameStore,
) -> None:
    store.save(SavedGame(250, [make_asteroid("Saved")]))
    type_answers(monkeypatch, "n", "1")

    start(
        FixedSource(make_asteroid("Fresh")),
        FixedSource(),
        make_arsenal(),
        300,
        store,
        lambda: HIT_ROLL,
    )

    output = capsys.readouterr().out
    assert "Incoming: Fresh" in output
    assert "Incoming: Saved" not in output
    assert store.load() is None


def test_start_ignores_a_damaged_save(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    path = tmp_path / "save.json"
    path.write_text("garbage", encoding="utf-8")
    type_answers(monkeypatch, "1")

    start(
        FixedSource(make_asteroid("Fresh")),
        FixedSource(),
        make_arsenal(),
        300,
        GameStore(path),
        lambda: HIT_ROLL,
    )

    output = capsys.readouterr().out
    assert "The saved game could not be read. Starting a new game" in output
    assert "Incoming: Fresh" in output
    assert not path.exists()


def test_a_save_that_fails_is_reported_without_crashing(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    def quit_now(_prompt: str) -> str:
        raise KeyboardInterrupt

    monkeypatch.setattr("builtins.input", quit_now)
    blocker = tmp_path / "not-a-folder"
    blocker.write_text("x", encoding="utf-8")
    store = GameStore(blocker / "save.json")

    play(
        Base(budget=300, arsenal=make_arsenal()),
        [make_asteroid()],
        lambda: HIT_ROLL,
        store,
    )

    output = capsys.readouterr().out
    assert "Mission aborted" in output
    assert output.rstrip().endswith("The game could not be saved")


def test_only_yes_or_no_answers_the_saved_game_question(
    monkeypatch: pytest.MonkeyPatch, store: GameStore
) -> None:
    store.save(SavedGame(250, [make_asteroid("Saved")]))
    type_answers(monkeypatch, "", "yes", "1", "Y")

    assert offer_saved_game(store) == SavedGame(250, [make_asteroid("Saved")])


def test_quitting_at_the_saved_game_question_keeps_the_save(
    monkeypatch: pytest.MonkeyPatch, store: GameStore
) -> None:
    def quit_now(_prompt: str) -> str:
        raise KeyboardInterrupt

    store.save(SavedGame(250, [make_asteroid("Saved")]))
    monkeypatch.setattr("builtins.input", quit_now)

    start(FixedSource(), FixedSource(), make_arsenal(), 300, store)

    assert store.load() == SavedGame(250, [make_asteroid("Saved")])


def test_answering_no_removes_the_saved_game_right_away(
    monkeypatch: pytest.MonkeyPatch, store: GameStore
) -> None:
    store.save(SavedGame(250, [make_asteroid("Saved")]))
    type_answers(monkeypatch, "n")

    start(SlowSource(), FixedSource(), make_arsenal(), 300, store)

    assert store.load() is None


def test_a_game_without_threats_removes_the_saved_game(store: GameStore) -> None:
    store.save(SavedGame(250, [make_asteroid("Saved")]))

    play(Base(budget=300, arsenal=make_arsenal()), [], lambda: HIT_ROLL, store)

    assert store.load() is None


def test_a_save_that_cannot_be_removed_is_only_reported(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    folder = tmp_path / "save.json"
    folder.mkdir()
    (folder / "inside").write_text("x", encoding="utf-8")

    play(
        Base(budget=300, arsenal=make_arsenal()),
        [],
        lambda: HIT_ROLL,
        GameStore(folder),
    )

    assert "The saved game could not be removed" in capsys.readouterr().out
