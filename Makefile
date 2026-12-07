test:
	pytest

lint:
	ruff check . && ruff format --check . && mypy --strict src

golden:
	pytest tests/test_golden.py

web:
	node --test tests/web/

demo:
	python -m pointing_lab web --out docs/demo

bench:
	python benchmarks/bench.py

.PHONY: test lint golden web demo bench
