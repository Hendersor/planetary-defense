from planetary_defense.asteroid import Asteroid
from planetary_defense.defenses import Missile
from planetary_defense.radar import MAX_THREATS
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


def test_report_explains_when_the_threat_list_is_capped() -> None:
    rocks = [
        make_asteroid(name=f"Rock {hours}", arrival_hours=hours)
        for hours in range(1, MAX_THREATS + 3)
    ]

    report = build_report(rocks, [HAWK])

    assert f"Only the first {MAX_THREATS} of {MAX_THREATS + 2}" in report


def test_report_has_no_limit_line_when_every_threat_fits() -> None:
    assert "Only the first" not in build_report([make_asteroid()], [HAWK])
