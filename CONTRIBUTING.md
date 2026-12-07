# Contributing

1. Fork and clone the repo.
2. Create a virtual environment: `python -m venv .venv && source .venv/bin/activate`.
3. Install dev deps: `pip install -e ".[dev]"`.
4. Install pre-commit hooks: `pre-commit install`.
5. Run tests: `make test`.
6. Run lint: `make lint`.
7. Submit a pull request with a clear description.

## Code style

- Use `ruff` for linting and formatting.
- Use `mypy --strict` for type checking.
- Write tests for new features.
- Keep commits conventional (feat:, fix:, docs:, chore:).
