.PHONY: check lint format typecheck test setup

check: lint typecheck test

lint:
	uv run ruff check .

format:
	uv run ruff format .

typecheck:
	uv run pyright

test:
	uv run pytest -q

setup:
	uv sync
