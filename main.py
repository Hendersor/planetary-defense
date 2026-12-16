from planetary_defense.display import format_radar
from planetary_defense.sample_data import SAMPLE_ASTEROIDS


def main() -> None:
    print("Planetary Defense: radar online")
    print(format_radar(SAMPLE_ASTEROIDS))


if __name__ == "__main__":
    main()
