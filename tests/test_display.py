from planetary_defense.asteroid import Asteroid
from planetary_defense.defenses import Defense, Laser, Missile
from planetary_defense.display import (
    format_alert,
    format_arrivals,
    format_defense_line,
    format_defense_options,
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
HAWK = Missile(name="Hawk", cost=100, max_diameter_m=50)
TITAN = Missile(name="Titan", cost=300, max_diameter_m=200)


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


def test_format_defense_options_without_asteroids_shows_only_the_title() -> None:
    defenses: list[Defense] = [Missile(name="Hawk", cost=100, max_diameter_m=50)]

    assert format_defense_options([], defenses) == "Defense options"


def test_format_defense_line_shows_each_defense_as_a_percentage() -> None:
    big_rock = Asteroid(
        name="Big Rock",
        diameter_m=100.0,
        speed_km_s=10.0,
        miss_distance_km=1_000_000,
        is_hazardous=True,
    )

    result = format_defense_line(big_rock, [HAWK, TITAN])

    assert result == "Big Rock: Hawk 45% | Titan 90%"


def test_format_defense_options_shows_one_line_per_asteroid() -> None:
    result = format_defense_options([TEST_ASTEROID, TEST_ASTEROID], [HAWK])

    assert result == "Defense options\nTest Rock: Hawk 90%\nTest Rock: Hawk 90%"


def test_format_defense_line_mixes_different_defenses() -> None:
    ray = Laser(name="Ray", cost=200, hours_needed=TEST_ASTEROID.arrival_hours * 2)

    result = format_defense_line(TEST_ASTEROID, [HAWK, ray])

    assert result == "Test Rock: Hawk 90% | Ray 50%"
