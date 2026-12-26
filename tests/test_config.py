import pytest

from planetary_defense.config import API_KEY_VARIABLE, DEMO_KEY, nasa_api_key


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
