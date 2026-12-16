from planetary_defense.asteroid import Asteroid

POSITION_WIDTH = 3
NAME_WIDTH = 16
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
    hazard = "YES" if asteroid["is_hazardous"] else "no"
    return (
        f"{position:>{POSITION_WIDTH}}  "
        f"{asteroid['name']:<{NAME_WIDTH}}"
        f"{asteroid['diameter_m']:>{NUMBER_WIDTH}.1f}"
        f"{asteroid['speed_km_s']:>{NUMBER_WIDTH}.1f}"
        f"{asteroid['miss_distance_km']:>{NUMBER_WIDTH},.0f}"
        f"  {hazard}"
    )


def format_radar(asteroids: list[Asteroid]) -> str:
    lines = [format_header()]
    for position, asteroid in enumerate(asteroids, start=1):
        lines.append(format_row(position, asteroid))
    return "\n".join(lines)
