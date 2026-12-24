# Planetary Defense

A turn-based strategy game for the terminal. Real asteroids that pass near Earth today become incoming threats, and you decide which defenses to launch with a limited budget.

The project is in progress: for now, the program shows a radar with sample asteroids, how many are hazardous or urgent, and when each one arrives. For each hazardous asteroid it lists the available defenses (missiles, a laser and an impactor) with their chance of success.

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
