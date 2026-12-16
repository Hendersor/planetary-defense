from planetary_defense.asteroid import Asteroid
from planetary_defense.display import format_radar, format_row

TEST_ASTEROID: Asteroid = {
    "name": "Test Rock",
    "diameter_m": 50.0,
    "speed_km_s": 10.0,
    "miss_distance_km": 1_000_000,
    "is_hazardous": False,
}


def test_format_row_formats_the_number() -> None:
    row = format_row(1, TEST_ASTEROID)

    assert row.split() == ["1", "Test", "Rock", "50.0", "10.0", "1,000,000", "no"]


def test_format_radar_numbers_the_rows_from_one() -> None:
    lines = format_radar([TEST_ASTEROID, TEST_ASTEROID]).splitlines()
    assert len(lines) == 3
    assert lines[1].split()[0] == "1"
    assert lines[2].split()[0] == "2"
