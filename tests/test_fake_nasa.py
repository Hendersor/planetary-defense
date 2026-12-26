import threading
from collections.abc import Iterator
from http.server import ThreadingHTTPServer

import httpx
import pytest

from fake_nasa.server import FEED_PATH, FeedHandler
from planetary_defense.nasa import NasaSource
from planetary_defense.radar import find_hazardous


@pytest.fixture
def fake_nasa_url() -> Iterator[str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), FeedHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address[:2]
    yield f"http://{host!s}:{port}"
    server.shutdown()
    server.server_close()


def test_the_game_can_play_with_the_fake_feed(fake_nasa_url: str) -> None:
    source = NasaSource(api_key="TEST_KEY", feed_url=fake_nasa_url + FEED_PATH)

    asteroids = source.fetch()

    assert len(asteroids) == 6
    assert [asteroid.name for asteroid in find_hazardous(asteroids)] == [
        "2026 FA1",
        "4183 (1959 FC)",
        "2026 FE5",
    ]


def test_other_paths_are_not_found(fake_nasa_url: str) -> None:
    response = httpx.get(fake_nasa_url + "/other")

    assert response.status_code == 404
