from planetary_defense.asteroid import Asteroid


def test_str_shows_name_size_and_speed() -> None:
    asteroid = Asteroid(
        name="Big Rock",
        diameter_m=1234.56,
        speed_km_s=10.04,
        miss_distance_km=72_000,
        is_hazardous=True,
    )

    assert str(asteroid) == "Big Rock (1,234.6 m at 10.0 km/s)"
