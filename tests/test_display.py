from planetary_defense.asteroid import Asteroid
from planetary_defense.base import Base
from planetary_defense.defenses import Defense, Laser, Missile
from planetary_defense.display import (
    format_alert,
    format_arrivals,
    format_defense_line,
    format_defense_options,
    format_game_over,
    format_menu,
    format_radar,
    format_row,
    format_saved_game,
    format_summary,
    format_threat_limit,
    format_threats,
    format_turn_result,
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


def test_format_menu_numbers_each_defense_with_its_chance_and_cost() -> None:
    base = Base(budget=400, arsenal=[HAWK, TITAN])

    assert format_menu(TEST_ASTEROID, base) == (
        "Incoming: Test Rock (50.0 m at 10.0 km/s), arrives in 27.8 h\n"
        "Budget: 400\n"
        "1. Hawk: 90%, cost 100\n"
        "2. Titan: 90%, cost 300"
    )


def test_format_turn_result_shows_the_chance_and_the_outcome() -> None:
    assert format_turn_result(0.95, stopped=True) == (
        "Combined chance 95%. Asteroid stopped"
    )
    assert format_turn_result(0.4, stopped=False) == (
        "Combined chance 40%. Missed: the asteroid hits Earth"
    )


def test_format_game_over_shows_the_budget_left_only_on_a_win() -> None:
    assert format_game_over(won=True, budget=150) == "Earth is safe. Budget left: 150"
    assert format_game_over(won=False, budget=150) == "Game over"


def test_format_row_keeps_columns_aligned_for_long_real_names() -> None:
    long_name = Asteroid(
        name="101955 Bennu (1999 RQ36)",
        diameter_m=TEST_ASTEROID.diameter_m,
        speed_km_s=TEST_ASTEROID.speed_km_s,
        miss_distance_km=TEST_ASTEROID.miss_distance_km,
        is_hazardous=False,
    )

    assert len(format_row(1, long_name)) == len(format_row(1, TEST_ASTEROID))


def test_format_threat_limit_says_how_many_are_left_out() -> None:
    assert format_threat_limit(5, 8) == (
        "Only the first 5 of 8 hazardous asteroids are in this game"
    )


def test_format_saved_game_shows_the_budget_and_threats_left() -> None:
    assert format_saved_game(450, 2) == "Saved game found: budget 450, threats left: 2"
