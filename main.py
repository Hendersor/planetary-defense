from planetary_defense.config import nasa_api_key
from planetary_defense.console import start
from planetary_defense.nasa import NasaSource
from planetary_defense.sample_data import (
    SAMPLE_DEFENSES,
    STARTING_BUDGET,
    SampleSource,
)
from planetary_defense.storage import GameStore


def main() -> None:
    start(
        NasaSource(nasa_api_key()),
        SampleSource(),
        SAMPLE_DEFENSES,
        STARTING_BUDGET,
        GameStore(),
    )


if __name__ == "__main__":
    main()
