from planetary_defense.asteroid import Asteroid
from planetary_defense.defenses import Missile
from planetary_defense.report import WELCOME, build_report
from tests.factories import make_asteroid

HARMLESS = Asteroid(
    name="Harmless",
    diameter_m=10.0,
    speed_km_s=5.0,
    miss_distance_km=900_000,
    is_hazardous=False,
)
HAWK = Missile(name="Hawk", cost=100, max_diameter_m=50)


def lines_after(report: str, title: str) -> list[str]:
    after = report.split(f"\n{title}\n")[1]
    return after.split("\n")


def test_report_starts_with_the_welcome_message() -> None:
    assert build_report([HARMLESS], [HAWK]).startswith(WELCOME)


def test_report_lists_threats_in_order_of_arrival() -> None:
    late = make_asteroid(name="Late", arrival_hours=300)
    early = make_asteroid(name="Early", arrival_hours=5)

    report = build_report([late, HARMLESS, early], [HAWK])

    threats = lines_after(report, "Threats")
    assert threats[0].startswith("- Early")
    assert threats[1].startswith("- Late")
    assert lines_after(report, "Defense options")[0].startswith("Early:")


def test_report_counts_only_hazardous_asteroids() -> None:
    report = build_report([make_asteroid(), HARMLESS], [HAWK])

    assert "Hazardous: 1 |" in report
    assert "Harmless:" not in report.split("Defense options")[1]
