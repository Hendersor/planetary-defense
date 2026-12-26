from planetary_defense.config import nasa_api_key, nasa_feed_url, save_folder
from planetary_defense.console import start
from planetary_defense.nasa import NasaSource
from planetary_defense.sample_data import (
    SAMPLE_DEFENSES,
    STARTING_BUDGET,
    SampleSource,
)
from planetary_defense.storage import SAVE_FILE_NAME, GameStore


def main() -> None:
    start(
        NasaSource(nasa_api_key(), nasa_feed_url()),
        SampleSource(),
        SAMPLE_DEFENSES,
        STARTING_BUDGET,
        GameStore(save_folder() / SAVE_FILE_NAME),
    )


if __name__ == "__main__":
    main()
