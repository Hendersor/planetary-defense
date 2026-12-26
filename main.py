from planetary_defense.base import Base
from planetary_defense.console import play
from planetary_defense.radar import find_threats
from planetary_defense.report import build_report
from planetary_defense.sample_data import (
    SAMPLE_ASTEROIDS,
    SAMPLE_DEFENSES,
    STARTING_BUDGET,
)


def main() -> None:
    print(build_report(SAMPLE_ASTEROIDS, SAMPLE_DEFENSES))
    play(Base(STARTING_BUDGET, SAMPLE_DEFENSES), find_threats(SAMPLE_ASTEROIDS))


if __name__ == "__main__":
    main()
