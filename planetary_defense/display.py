from planetary_defense.asteroid import Asteroid, SizeClass
from planetary_defense.base import Base
from planetary_defense.defenses import Defense

POSITION_WIDTH = 3
NAME_WIDTH = 26
NUMBER_WIDTH = 14


def format_header() -> str:
    return (
        f"{'#':>{POSITION_WIDTH}}  "
        f"{'Name':<{NAME_WIDTH}}"
        f"{'Size (m)':>{NUMBER_WIDTH}}"
        f"{'Speed (km/s)':>{NUMBER_WIDTH}}"
        f"{'Distance (km)':>{NUMBER_WIDTH}}"
        "  Hazard"
    )


def format_row(position: int, asteroid: Asteroid) -> str:
    hazard = "YES" if asteroid.is_hazardous else "no"
    return (
        f"{position:>{POSITION_WIDTH}}  "
        f"{asteroid.name:<{NAME_WIDTH}}"
        f"{asteroid.diameter_m:>{NUMBER_WIDTH}.1f}"
        f"{asteroid.speed_km_s:>{NUMBER_WIDTH}.1f}"
        f"{asteroid.miss_distance_km:>{NUMBER_WIDTH},.0f}"
        f"  {hazard}"
    )


def format_radar(asteroids: list[Asteroid]) -> str:
    rows = [
        format_row(position, asteroid)
        for position, asteroid in enumerate(asteroids, start=1)
    ]
    return "\n".join([format_header()] + rows)


def format_summary(hazardous_count: int, size_classes: set[SizeClass]) -> str:
    sizes = ", ".join(sorted(size_classes))
    return f"Hazardous: {hazardous_count} | Sizes: {sizes}"


def format_arrivals(arrival_hours: dict[str, float]) -> str:
    lines = [f"{name}: {hours:,.1f} h" for name, hours in arrival_hours.items()]
    return "\n".join(["Time to arrival"] + lines)


def format_alert(urgent_count: int, next_arrival_hours: float | None) -> str:
    if next_arrival_hours is None:
        return "No incoming asteroids"
    return f"Urgent: {urgent_count} | Next arrival: {next_arrival_hours:,.1f} h"


def format_threats(asteroids: list[Asteroid]) -> str:
    lines = [f"- {asteroid}" for asteroid in asteroids]
    return "\n".join(["Threats"] + lines)


def format_threat_limit(shown: int, hazardous: int) -> str:
    return f"Only the first {shown} of {hazardous} hazardous asteroids are in this game"


def format_defense_line(asteroid: Asteroid, defenses: list[Defense]) -> str:
    options = [
        f"{defense.name} {defense.success_chance(asteroid):.0%}" for defense in defenses
    ]
    return f"{asteroid.name}: " + " | ".join(options)


def format_defense_options(asteroids: list[Asteroid], defenses: list[Defense]) -> str:
    lines = [format_defense_line(asteroid, defenses) for asteroid in asteroids]
    return "\n".join(["Defense options"] + lines)


def format_menu(asteroid: Asteroid, base: Base) -> str:
    lines = [
        f"{number}. {defense.name}: "
        f"{defense.success_chance(asteroid):.0%}, cost {defense.cost}"
        for number, defense in enumerate(base.arsenal, start=1)
    ]
    incoming = f"Incoming: {asteroid}, arrives in {asteroid.arrival_hours:,.1f} h"
    return "\n".join([incoming, f"Budget: {base.budget}"] + lines)


def format_turn_result(chance: float, stopped: bool) -> str:
    outcome = "Asteroid stopped" if stopped else "Missed: the asteroid hits Earth"
    return f"Combined chance {chance:.0%}. {outcome}"


def format_saved_game(budget: int, threats_left: int) -> str:
    return f"Saved game found: budget {budget}, threats left: {threats_left}"


def format_game_over(won: bool, budget: int) -> str:
    if won:
        return f"Earth is safe. Budget left: {budget}"
    return "Game over"
