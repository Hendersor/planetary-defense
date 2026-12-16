from planetary_defense.display import format_asteroid
from planetary_defense.sample_data import SAMPLE_ASTEROIDS


def main() -> None:
    print("Planetary Defense: radar online")
    for asteroid in SAMPLE_ASTEROIDS:
        print(format_asteroid(asteroid))


if __name__ == "__main__":
    main()
