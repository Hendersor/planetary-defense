from planetary_defense.sample_data import SAMPLE_ASTEROIDS, SampleSource


def test_sample_source_returns_a_copy_of_the_sample_asteroids() -> None:
    asteroids = SampleSource().fetch()

    assert asteroids == SAMPLE_ASTEROIDS
    assert asteroids is not SAMPLE_ASTEROIDS
