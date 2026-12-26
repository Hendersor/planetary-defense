from planetary_defense.radar import MAX_THREATS
from planetary_defense.sample_data import (
    SAMPLE_ASTEROIDS,
    SAMPLE_DEFENSES,
    STARTING_BUDGET,
    SampleSource,
)


def test_sample_source_returns_a_copy_of_the_sample_asteroids() -> None:
    asteroids = SampleSource().fetch()

    assert asteroids == SAMPLE_ASTEROIDS
    assert asteroids is not SAMPLE_ASTEROIDS


def test_the_starting_budget_covers_the_cheapest_defense_every_turn() -> None:
    cheapest = min(defense.cost for defense in SAMPLE_DEFENSES)

    assert MAX_THREATS * cheapest <= STARTING_BUDGET
