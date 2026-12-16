from planetary_defense.display import format_arrivals, format_radar, format_summary
from planetary_defense.radar import (
    find_hazardous,
    find_size_classes,
    map_arrival_hours,
)
from planetary_defense.sample_data import SAMPLE_ASTEROIDS


def main() -> None:
    hazardous = find_hazardous(SAMPLE_ASTEROIDS)
    size_classes = find_size_classes(SAMPLE_ASTEROIDS)
    arrival_hours = map_arrival_hours(SAMPLE_ASTEROIDS)

    print("Planetary Defense: radar online")
    print(format_radar(SAMPLE_ASTEROIDS))
    print(format_summary(len(hazardous), size_classes))
    print(format_arrivals(arrival_hours))


if __name__ == "__main__":
    main()
