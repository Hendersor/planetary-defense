# Planetary Defense

A turn-based strategy game for the terminal. Real asteroids that pass near Earth this week become incoming threats, and you decide which defenses to launch with a limited budget.

The game asks NASA for the asteroids that pass near Earth this week; if NASA cannot be reached, it uses sample asteroids instead. It shows a radar with how many are hazardous or urgent and when each one arrives, and lists the available defenses (missiles, a laser and an impactor) with their chance of success against each threat. A week without hazardous asteroids means there is nothing to defend. The game takes the five hazardous asteroids that would arrive first. Arrival time is part of the game's fiction: it is the closest-approach distance divided by the speed, as if each asteroid flew straight at Earth.

## How to play

- Each hazardous asteroid is one turn, in order of arrival, up to five per game.
- Your base starts with a budget of 600. Choose one or more defenses by number (for example `1 3`), or press Enter to launch none.
- Each defense can be used every turn, once per turn, and is paid every time. A launch you cannot afford is refused.
- The defenses' chances combine, and the dice decide. Stop every asteroid to win; the first one that gets through ends the game.
- Press Ctrl+C to quit at any time. Quitting during a game saves your budget and the threats left in `savegame.json`, in the folder you run the game from (or in `SAVE_FOLDER`, see below); the next time you run it there, it offers to continue. Closing the window does not save, and a finished game removes the file.

## Stack

- Python 3.14
- [uv](https://docs.astral.sh/uv/) for the virtual environment and dependencies
- [pytest](https://docs.pytest.org/) for tests
- [Ruff](https://docs.astral.sh/ruff/) for lint and formatting
- [mypy](https://mypy.readthedocs.io/) for type checking
- [httpx](https://www.python-httpx.org/) to call the [NASA NeoWs API](https://api.nasa.gov/)
- [python-dotenv](https://saurabh-kumar.com/python-dotenv/) to read the settings from `.env`
- [Docker](https://docs.docker.com/) and Docker Compose to run the game, alone or next to a fake NASA

## Getting started

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Install the dependencies. uv creates `.venv` and installs the right Python version if needed:

   ```
   uv sync
   ```

3. Optional: get a free key at [api.nasa.gov](https://api.nasa.gov/), copy `.env.example` to `.env` and paste it there. Without a key the game uses `DEMO_KEY`, which allows only a few requests per hour.
   Two more optional settings go in the same `.env` (or as environment variables): `NASA_FEED_URL` points the game at another feed with the same format as NASA's, and `SAVE_FOLDER` sets the folder for `savegame.json`. The API key is sent to whatever address `NASA_FEED_URL` holds, so only point it at a service you trust.

4. Activate the local commit-msg hook:

   ```
   git config core.hooksPath .githooks
   ```

## Commands

| Task | Command |
| --- | --- |
| Run the game | `uv run main.py` |
| Run the tests | `uv run pytest` |
| Lint | `uv run ruff check .` |
| Format | `uv run ruff format .` |
| Check types | `uv run mypy` |

## Play with Docker

Every merge to `main` publishes the image to the GitHub Container Registry:

```
docker run -it --rm -v planetary-saves:/saves ghcr.io/hendersor/planetary-defense
```

Docker keeps the image it already downloaded; run `docker pull ghcr.io/hendersor/planetary-defense` to get the latest one. Each image is also tagged with the first seven characters of its commit, and releases (git tags such as `v1.0.0`) with their version, for example `ghcr.io/hendersor/planetary-defense:1.0.0` or `:1.0`.

To build the image yourself instead:

```
docker build -t planetary-defense .
docker run -it --rm -v planetary-saves:/saves planetary-defense
```

The image sets `SAVE_FOLDER=/saves`, so the saved game lives in the `planetary-saves` volume and survives the container. To use your own API key, pass `.env` when the container starts; it is never copied into the image. Keep `-e SAVE_FOLDER=/saves` in that command, because a `SAVE_FOLDER` line in `.env` would otherwise replace the image's setting and the save would be lost with the container:

```
docker run -it --rm --env-file .env -e SAVE_FOLDER=/saves -v planetary-saves:/saves planetary-defense
```

Write the key in `.env` without quotes: Docker passes the value as it is. Stopping the container with `docker stop` does not save the game; quit with Ctrl+C instead.

## Play against a fake NASA with compose

`compose.yaml` starts the game next to `fake_nasa`, a small server that answers like NASA's feed with the same six asteroids every time (`fake_nasa/feed.json`). It needs no key and no internet, so every new game starts with the same asteroids (the dice still change):

```
docker compose run --build --rm game
docker compose down
```

`--build` rebuilds the images when the code or the feed changed. The game waits until the fake NASA answers its health check. Its saves go to the `saves` volume of the compose project; `docker compose down -v` removes it too.
