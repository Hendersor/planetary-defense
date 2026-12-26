import os
from pathlib import Path

from dotenv import load_dotenv

API_KEY_VARIABLE = "NASA_API_KEY"
FEED_URL_VARIABLE = "NASA_FEED_URL"
SAVE_FOLDER_VARIABLE = "SAVE_FOLDER"
DEMO_KEY = "DEMO_KEY"
DEFAULT_FEED_URL = "https://api.nasa.gov/neo/rest/v1/feed"
CURRENT_FOLDER = "."


def read_setting(variable: str, default: str) -> str:
    load_dotenv()
    return os.getenv(variable) or default


def nasa_api_key() -> str:
    return read_setting(API_KEY_VARIABLE, DEMO_KEY)


def nasa_feed_url() -> str:
    return read_setting(FEED_URL_VARIABLE, DEFAULT_FEED_URL)


def save_folder() -> Path:
    return Path(read_setting(SAVE_FOLDER_VARIABLE, CURRENT_FOLDER))
