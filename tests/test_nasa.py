import traceback
from datetime import date
from typing import Any

import httpx
import pytest

from planetary_defense.exceptions import SourceUnavailableError
from planetary_defense.nasa import (
    NasaSource,
    clean_name,
    parse_feed,
    parse_neo,
)

TODAY = date(2026, 12, 26)
FEED_URL = "http://fake-nasa/feed"


def make_neo(name: str = "(2026 AB)", hazardous: Any = True) -> dict[str, Any]:
    return {
        "name": name,
        "is_potentially_hazardous_asteroid": hazardous,
        "estimated_diameter": {
            "meters": {"estimated_diameter_min": 100.0, "estimated_diameter_max": 300.0}
        },
        "close_approach_data": [
            {
                "relative_velocity": {"kilometers_per_second": "12.5"},
                "miss_distance": {"kilometers": "4500000.0"},
            }
        ],
    }


def make_feed(*neos: dict[str, Any]) -> dict[str, Any]:
    return {"near_earth_objects": {"2026-12-26": list(neos)}}


def make_source(handler: Any) -> NasaSource:
    return NasaSource(
        api_key="TEST_KEY",
        feed_url=FEED_URL,
        today=lambda: TODAY,
        transport=httpx.MockTransport(handler),
    )


@pytest.mark.parametrize(
    ("raw", "clean"),
    [("(2026 AB)", "2026 AB"), ("393569 (2003 JC13)", "393569 (2003 JC13)")],
)
def test_clean_name_removes_only_surrounding_parentheses(raw: str, clean: str) -> None:
    assert clean_name(raw) == clean


def test_parse_neo_converts_text_numbers_and_averages_the_diameter() -> None:
    assert parse_neo(make_neo()) == {
        "name": "2026 AB",
        "diameter_m": 200.0,
        "speed_km_s": 12.5,
        "miss_distance_km": 4_500_000.0,
        "is_hazardous": True,
    }


def test_parse_neo_rejects_a_name_that_is_not_text() -> None:
    neo = make_neo()
    neo["name"] = None

    with pytest.raises(TypeError, match="Name must be text"):
        parse_neo(neo)


def test_parse_neo_rejects_a_hazard_flag_that_is_not_a_boolean() -> None:
    with pytest.raises(TypeError, match="Hazard flag"):
        parse_neo(make_neo(hazardous="false"))


def test_parse_feed_skips_records_it_cannot_use() -> None:
    broken = make_neo(name="Broken")
    del broken["close_approach_data"]
    zero_speed = make_neo(name="Frozen")
    zero_speed["close_approach_data"][0]["relative_velocity"] = {
        "kilometers_per_second": "0"
    }

    asteroids = parse_feed(make_feed(make_neo(), broken, zero_speed))

    assert [asteroid.name for asteroid in asteroids] == ["2026 AB"]


@pytest.mark.parametrize(
    "payload",
    [{}, [], "error", {"near_earth_objects": []}, {"near_earth_objects": {"day": 5}}],
)
def test_parse_feed_rejects_an_unexpected_answer(payload: Any) -> None:
    with pytest.raises(SourceUnavailableError, match="unexpected answer"):
        parse_feed(payload)


def test_fetch_asks_for_the_next_week_with_the_api_key() -> None:
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=make_feed(make_neo()))

    asteroids = make_source(answer).fetch()

    [request] = requests
    assert str(request.url).startswith(FEED_URL)
    assert dict(request.url.params) == {
        "start_date": "2026-12-26",
        "end_date": "2027-01-01",
        "api_key": "TEST_KEY",
    }
    assert [asteroid.name for asteroid in asteroids] == ["2026 AB"]


def test_fetch_reports_an_error_status_without_the_api_key() -> None:
    source = make_source(lambda _request: httpx.Response(429))

    with pytest.raises(SourceUnavailableError) as caught:
        source.fetch()

    assert str(caught.value) == "NASA answered with error 429"
    assert "TEST_KEY" not in "".join(traceback.format_exception(caught.value))


def test_fetch_reports_a_network_failure() -> None:
    def fail(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("offline", request=request)

    with pytest.raises(SourceUnavailableError, match="Could not reach NASA"):
        make_source(fail).fetch()


def test_fetch_reports_an_answer_that_is_not_json() -> None:
    source = make_source(lambda _request: httpx.Response(200, text="<html>"))

    with pytest.raises(SourceUnavailableError, match="unexpected answer"):
        source.fetch()


def test_parse_feed_fails_when_no_record_can_be_used() -> None:
    broken = make_neo()
    del broken["estimated_diameter"]

    with pytest.raises(SourceUnavailableError, match="no asteroid the game can use"):
        parse_feed(make_feed(broken))


def test_parse_feed_accepts_a_week_without_asteroids() -> None:
    assert parse_feed(make_feed()) == []


def test_fetch_hides_the_api_key_after_a_network_failure() -> None:
    def fail(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(f"offline: {request.url}", request=request)

    with pytest.raises(SourceUnavailableError) as caught:
        make_source(fail).fetch()

    assert "TEST_KEY" not in "".join(traceback.format_exception(caught.value))


def test_a_badly_written_feed_url_is_reported_as_unreachable() -> None:
    source = NasaSource(api_key="TEST_KEY", feed_url="http://fake-nasa:80a/feed")

    with pytest.raises(SourceUnavailableError, match="Could not reach NASA"):
        source.fetch()
