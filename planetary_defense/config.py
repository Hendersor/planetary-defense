import os

from dotenv import load_dotenv

API_KEY_VARIABLE = "NASA_API_KEY"
DEMO_KEY = "DEMO_KEY"


def nasa_api_key() -> str:
    load_dotenv()
    return os.getenv(API_KEY_VARIABLE) or DEMO_KEY
