from pathlib import Path

import pytest

from planetary_defense.config import (
    API_KEY_VARIABLE,
    DEFAULT_FEED_URL,
    DEMO_KEY,
    FEED_URL_VARIABLE,
    SAVE_FOLDER_VARIABLE,
    nasa_api_key,
    nasa_feed_url,
    save_folder,
)


@pytest.fixture(autouse=True)
def no_env_file(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("planetary_defense.config.load_dotenv", lambda: False)


def test_api_key_comes_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(API_KEY_VARIABLE, "MY_KEY")

    assert nasa_api_key() == "MY_KEY"


@pytest.mark.parametrize("value", [None, ""])
def test_api_key_falls_back_to_the_demo_key(
    monkeypatch: pytest.MonkeyPatch, value: str | None
) -> None:
    if value is None:
        monkeypatch.delenv(API_KEY_VARIABLE, raising=False)
    else:
        monkeypatch.setenv(API_KEY_VARIABLE, value)

    assert nasa_api_key() == DEMO_KEY


def test_feed_url_comes_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(FEED_URL_VARIABLE, "http://fake-nasa:8000/feed")

    assert nasa_feed_url() == "http://fake-nasa:8000/feed"


def test_feed_url_falls_back_to_the_real_nasa(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(FEED_URL_VARIABLE, raising=False)

    assert nasa_feed_url() == DEFAULT_FEED_URL


def test_save_folder_comes_from_the_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(SAVE_FOLDER_VARIABLE, "/saves")

    assert save_folder() == Path("/saves")


def test_save_folder_falls_back_to_the_current_folder(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(SAVE_FOLDER_VARIABLE, "")

    assert save_folder() == Path(".")
