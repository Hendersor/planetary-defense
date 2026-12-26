# Project: planetary-defense

This project follows the formato-estudio workflow. Load the `formato-estudio` skill at the start of every session and follow it.

- Technology being learned: intermediate Python and object-oriented Python (two courses, one project)
- Stack: see the Stack section below.
- Handed off to Claude (may write directly): styling, CSS, responsive layout, and accessibility attributes.

## Stack

- Language: Python 3.14, the current stable release.
- Package and environment manager: uv, which creates the virtual environment and manages dependencies.
- Tests: pytest, the de facto standard for Python testing.
- Lint and format: Ruff, a single fast tool for both.
- Type checking: mypy in strict mode, which verifies the type hints.
- HTTP client: httpx, added in block 5 to call the NASA NeoWs API.
- Settings: python-dotenv, added in block 5 to read the NASA API key from `.env`; since block 7 it also reads `NASA_FEED_URL` and `SAVE_FOLDER`.
- Build: the code is not compiled; the build is the Docker images (block 7). CI runs lint, type checking and tests, then builds the compose images and plays a game against the fake NASA. Pushes to `main` and `v*` tags publish the game image to `ghcr.io/hendersor/planetary-defense` (block 8).
- Structure: `main.py` at the root is the entry point; the game lives in the `planetary_defense/` package, tests in `tests/`. `fake_nasa/` is a fake NASA feed used by `compose.yaml` and CI; it is not part of the game.

## Code design

These rules apply from block 1 on, to every block and every review.

- Modular from the start: each module has one responsibility. New code goes in the module that owns that responsibility, or in a new one; never pile logic into `main.py`.
- `main.py` only wires the pieces together and starts the game.
- Keep calculations, terminal output and input, and external access (network, files) in separate modules. Calculations return values; they never print.
- Clean code: descriptive names, small functions that do one thing, no magic numbers (use named constants), no duplicated logic, no commented-out code.
- SOLID, introduced as the syllabus reaches it:
  - Single responsibility: from block 1, in functions and modules.
  - Open/closed and Liskov substitution: block 3, when a new defense is added without changing existing code and any defense can replace another.
  - Interface segregation and dependency inversion: block 5, when the game depends on a small `Protocol` instead of the NASA client.
- No abstractions without a current need: add a class, layer or pattern only when the code in front of us requires it.
- When teaching a sub-block, say in one line which module the code belongs to and why.

### Planned modules

| Module | Responsibility | Block |
| --- | --- | --- |
| `sample_data.py` | Example asteroids and defenses | 1 |
| `radar.py` | Filter and summarize asteroids | 1 |
| `display.py` | Turn data into terminal text | 1 |
| `asteroid.py` | The `Asteroid` class | 2 |
| `defenses.py` | Abstract defense and its variants | 3 |
| `validation.py` | Shared number rules (positive, non-negative) | 3 |
| `base.py` | Budget, arsenal and launching defenses | 4 |
| `exceptions.py` | The game's own errors | 4 |
| `game.py` | Turn rules: launch the chosen defenses and roll the dice | 4 |
| `console.py` | Terminal input and the game loop | 4 |
| `report.py` | Compose the radar report shown before the game | 5 |
| `nasa.py` | NASA API client and feed parsing | 5 |
| `sources.py` | The `AsteroidSource` protocol the game depends on | 5 |
| `config.py` | Read settings such as the API key | 5 |
| `storage.py` | Save and load the game as JSON | 6 |
| `fake_nasa/server.py` | A fake NASA feed for compose and CI (not part of the game) | 7 |
