from planetary_defense.display import (
    format_alert,
    format_arrivals,
    format_defense_options,
    format_radar,
    format_summary,
    format_threats,
)
from planetary_defense.radar import (
    find_hazardous,
    find_next_arrival_hours,
    find_size_classes,
    find_urgent,
    map_arrival_hours,
)
from planetary_defense.sample_data import SAMPLE_ASTEROIDS, SAMPLE_DEFENSES


def main() -> None:
    hazardous = find_hazardous(SAMPLE_ASTEROIDS)
    size_classes = find_size_classes(SAMPLE_ASTEROIDS)
    arrival_hours = map_arrival_hours(SAMPLE_ASTEROIDS)
    urgent = find_urgent(SAMPLE_ASTEROIDS)
    next_arrival_hours = find_next_arrival_hours(SAMPLE_ASTEROIDS)

    print("Planetary Defense: radar online")
    print(format_radar(SAMPLE_ASTEROIDS))
    print(format_summary(len(hazardous), size_classes))
    print(format_alert(len(urgent), next_arrival_hours))
    print(format_arrivals(arrival_hours))
    print(format_threats(hazardous))
    print(format_defense_options(hazardous, SAMPLE_DEFENSES))


if __name__ == "__main__":
    main()
