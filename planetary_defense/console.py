import random

from planetary_defense.asteroid import Asteroid
from planetary_defense.base import Base
from planetary_defense.defenses import Defense
from planetary_defense.display import (
    format_game_over,
    format_menu,
    format_saved_game,
    format_turn_result,
)
from planetary_defense.exceptions import (
    GameError,
    InvalidChoiceError,
    SaveFileError,
    SourceUnavailableError,
)
from planetary_defense.game import Roll, play_turn
from planetary_defense.radar import find_threats
from planetary_defense.report import build_report
from planetary_defense.sources import AsteroidSource
from planetary_defense.storage import GameStore, SavedGame

PROMPT = "Choose defenses (for example 1 3), or press Enter to launch none: "
QUIT_MESSAGE = "\nMission aborted"
LOADING_MESSAGE = "Looking for asteroids..."
FALLBACK_MESSAGE = "Using the sample asteroids instead"
CONTINUE_PROMPT = "Continue it? [y/n]: "
YES = "y"
NO = "n"
NEW_GAME_MESSAGE = "Starting a new game"
SAVED_MESSAGE = "Game saved. Run the game again to continue it"
NO_THREATS_MESSAGE = "No hazardous asteroids on the radar. Earth is safe for now"


def load_asteroids(source: AsteroidSource, fallback: AsteroidSource) -> list[Asteroid]:
    print(LOADING_MESSAGE)
    try:
        return source.fetch()
    except SourceUnavailableError as error:
        print(f"{error}. {FALLBACK_MESSAGE}")
        return fallback.fetch()


def parse_choices(text: str, arsenal: list[Defense]) -> list[Defense]:
    menu = {str(number): defense for number, defense in enumerate(arsenal, start=1)}
    chosen: list[Defense] = []
    for choice in text.split():
        if choice not in menu:
            raise InvalidChoiceError(choice)
        chosen.append(menu[choice])
    return chosen


def play_threat(base: Base, asteroid: Asteroid, roll: Roll) -> bool:
    print(format_menu(asteroid, base))
    while True:
        try:
            chosen = parse_choices(input(PROMPT), base.arsenal)
            chance, stopped = play_turn(base, asteroid, chosen, roll)
        except GameError as error:
            print(error)
            continue
        print(format_turn_result(chance, stopped))
        return stopped


def play_threats(base: Base, threats: list[Asteroid], roll: Roll) -> bool:
    # Removes each threat once it is stopped, so the list keeps the ones left to save.
    while threats:
        if not play_threat(base, threats[0], roll):
            return False
        threats.pop(0)
    return True


def keep_game(store: GameStore, game: SavedGame) -> None:
    try:
        store.save(game)
    except SaveFileError as error:
        print(error)
        return
    print(SAVED_MESSAGE)


def forget_game(store: GameStore) -> None:
    try:
        store.delete()
    except SaveFileError as error:
        print(error)


def ask_yes_or_no(prompt: str) -> bool:
    while True:
        answer = input(prompt).strip().lower()
        if answer in (YES, NO):
            return answer == YES


def offer_saved_game(store: GameStore) -> SavedGame | None:
    try:
        saved = store.load()
    except SaveFileError as error:
        print(f"{error}. {NEW_GAME_MESSAGE}")
        return None
    if saved is None:
        return None
    print(format_saved_game(saved.budget, len(saved.threats)))
    if ask_yes_or_no(CONTINUE_PROMPT):
        return saved
    forget_game(store)
    return None


def play(base: Base, threats: list[Asteroid], roll: Roll, store: GameStore) -> None:
    if not threats:
        print(NO_THREATS_MESSAGE)
        forget_game(store)
        return
    try:
        won = play_threats(base, threats, roll)
    except EOFError, KeyboardInterrupt:
        print(QUIT_MESSAGE)
        keep_game(store, SavedGame(base.budget, threats))
        return
    forget_game(store)
    print(format_game_over(won=won, budget=base.budget))


def new_game(
    source: AsteroidSource,
    fallback: AsteroidSource,
    arsenal: list[Defense],
    budget: int,
) -> SavedGame:
    asteroids = load_asteroids(source, fallback)
    print(build_report(asteroids, arsenal))
    return SavedGame(budget, find_threats(asteroids))


def start(
    source: AsteroidSource,
    fallback: AsteroidSource,
    arsenal: list[Defense],
    budget: int,
    store: GameStore,
    roll: Roll = random.random,
) -> None:
    try:
        game = offer_saved_game(store) or new_game(source, fallback, arsenal, budget)
    except EOFError, KeyboardInterrupt:
        print(QUIT_MESSAGE)
        return
    play(Base(game.budget, arsenal), game.threats, roll, store)
