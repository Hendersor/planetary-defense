# Planetary Defense

A turn-based strategy game for the terminal. Real asteroids that pass near Earth today become incoming threats, and you decide which defenses to launch with a limited budget.

The project is in progress: for now, the game uses sample asteroids. It shows a radar with how many are hazardous or urgent and when each one arrives, and lists the available defenses (missiles, a laser and an impactor) with their chance of success against each threat.

## How to play

- Each hazardous asteroid is one turn, in order of arrival.
- Your base starts with a budget of 600. Choose one or more defenses by number (for example `1 3`), or press Enter to launch none.
- Each defense can be used every turn, once per turn, and is paid every time. A launch you cannot afford is refused.
- The defenses' chances combine, and the dice decide. Stop every asteroid to win; the first one that gets through ends the game. Press Ctrl+C to quit at any time.

## Stack

- Python 3.14
- [uv](https://docs.astral.sh/uv/) for the virtual environment and dependencies
- [pytest](https://docs.pytest.org/) for tests
- [Ruff](https://docs.astral.sh/ruff/) for lint and formatting
- [mypy](https://mypy.readthedocs.io/) for type checking

## Getting started

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Install the dependencies. uv creates `.venv` and installs the right Python version if needed:

   ```
   uv sync
   ```

3. Activate the local commit-msg hook:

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
