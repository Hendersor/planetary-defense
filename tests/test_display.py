from planetary_defense.asteroid import Asteroid
from planetary_defense.display import (
    format_alert,
    format_arrivals,
    format_radar,
    format_row,
    format_summary,
    format_threats,
)

TEST_ASTEROID = Asteroid(
    name="Test Rock",
    diameter_m=50.0,
    speed_km_s=10.0,
    miss_distance_km=1_000_000,
    is_hazardous=False,
)


def test_format_row_formats_the_number() -> None:
    row = format_row(1, TEST_ASTEROID)

    assert row.split() == ["1", "Test", "Rock", "50.0", "10.0", "1,000,000", "no"]


def test_format_radar_numbers_the_rows_from_one() -> None:
    lines = format_radar([TEST_ASTEROID, TEST_ASTEROID]).splitlines()
    assert len(lines) == 3
    assert lines[1].split()[0] == "1"
    assert lines[2].split()[0] == "2"


def test_format_alert_shows_the_next_arrival() -> None:
    assert format_alert(1, 42.86) == "Urgent: 1 | Next arrival: 42.9 h"


def test_format_alert_without_asteroids() -> None:
    assert format_alert(0, None) == "No incoming asteroids"


def test_format_summary_sorts_the_sizes() -> None:
    assert format_summary(2, {"small", "large"}) == "Hazardous: 2 | Sizes: large, small"


def test_format_arrivals_shows_one_line_per_asteroid() -> None:
    result = format_arrivals({"Big Rock": 1234.56, "Small Rock": 1.0})

    assert result == "Time to arrival\nBig Rock: 1,234.6 h\nSmall Rock: 1.0 h"


def test_format_threats_lists_each_asteroid() -> None:
    result = format_threats([TEST_ASTEROID])

    assert result == "Threats\n- Test Rock (50.0 m at 10.0 km/s)"


def test_format_threats_without_asteroids_shows_only_the_title() -> None:
    assert format_threats([]) == "Threats"
