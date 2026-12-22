# AI Agent Instructions

## Commands

This is a **uv project**: run Python tools through `uv run`, never bare `python`, `python3` or `pip`. If a tool such as `ruff` is "command not found", run `uv sync` first.

```bash
uv sync                          # install the locked dependencies (uv.lock)
uv run pytest                    # tests; always use the Testing environment (see pyproject.toml)
uv run ruff check . --fix        # lint
uv run ruff format .             # format
uv add <package>                 # runtime dependency (uv add --dev for tooling); commit uv.lock
```

## Python Standards

- PEP 8, enforced by ruff (rules `E,F,I,UP,B,DJ`; target version from `requires-python`).
- Type hints on every function signature; docstrings on modules, classes and non-trivial functions.
- Return dataclasses or named tuples, never anonymous tuples.
- Raise application-specific exception classes, not generic ones.
- Name constants in `UPPER_SNAKE_CASE`, and prefer string-enum classes over repeated string literals. No magic numbers.
- Descriptive names (`is_active`, `has_permission`); avoid generic `helpers`/`utils` modules for business logic.
- Prefer small modules and reuse over duplication.

## Documentation

Keep README.md current for people: setup, custom management commands and the API docs link. Environment variables are listed in this file (see Settings and Environments).
