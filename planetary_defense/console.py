import random

from planetary_defense.asteroid import Asteroid
from planetary_defense.base import Base
from planetary_defense.defenses import Defense
from planetary_defense.display import format_game_over, format_menu, format_turn_result
from planetary_defense.exceptions import (
    GameError,
    InvalidChoiceError,
    SourceUnavailableError,
)
from planetary_defense.game import Roll, play_turn
from planetary_defense.radar import find_threats
from planetary_defense.report import build_report
from planetary_defense.sources import AsteroidSource

PROMPT = "Choose defenses (for example 1 3), or press Enter to launch none: "
QUIT_MESSAGE = "\nMission aborted"
LOADING_MESSAGE = "Looking for asteroids..."
FALLBACK_MESSAGE = "Using the sample asteroids instead"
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
    return all(play_threat(base, asteroid, roll) for asteroid in threats)


def play(base: Base, threats: list[Asteroid], roll: Roll) -> None:
    if not threats:
        print(NO_THREATS_MESSAGE)
        return
    won = play_threats(base, threats, roll)
    print(format_game_over(won=won, budget=base.budget))


def start(
    source: AsteroidSource,
    fallback: AsteroidSource,
    arsenal: list[Defense],
    budget: int,
    roll: Roll = random.random,
) -> None:
    try:
        asteroids = load_asteroids(source, fallback)
        print(build_report(asteroids, arsenal))
        play(Base(budget, arsenal), find_threats(asteroids), roll)
    except EOFError, KeyboardInterrupt:
        print(QUIT_MESSAGE)
