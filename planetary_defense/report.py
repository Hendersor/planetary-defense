from planetary_defense.asteroid import Asteroid
from planetary_defense.defenses import Defense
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
    find_threats,
    find_urgent,
    map_arrival_hours,
)

WELCOME = "Planetary Defense: radar online"


def build_report(asteroids: list[Asteroid], defenses: list[Defense]) -> str:
    threats = find_threats(asteroids)
    urgent = find_urgent(asteroids)
    sections = [
        WELCOME,
        format_radar(asteroids),
        format_summary(len(find_hazardous(asteroids)), find_size_classes(asteroids)),
        format_alert(len(urgent), find_next_arrival_hours(asteroids)),
        format_arrivals(map_arrival_hours(threats)),
        format_threats(threats),
        format_defense_options(threats, defenses),
    ]
    return "\n".join(sections)
