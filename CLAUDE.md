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
- Build: none, since this is a CLI that is not compiled. CI runs lint, type checking and tests.
- Structure: `main.py` at the root is the entry point; the game lives in the `planetary_defense/` package, tests in `tests/`.
