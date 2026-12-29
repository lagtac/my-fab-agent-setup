.PHONY: check lint format typecheck test setup

PY_TOOLS = src scripts tests

check: lint typecheck test

lint:
	uv run ruff check $(PY_TOOLS)

format:
	uv run ruff format $(PY_TOOLS)

typecheck:
	uv run pyright

test:
	uv run pytest -q

setup:
	uv sync
