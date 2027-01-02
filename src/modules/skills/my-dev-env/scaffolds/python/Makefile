.PHONY: check lint format typecheck test setup

check: lint typecheck test

lint:
	uv run ruff check .

format:
	uv run ruff format .

typecheck:
	uv run pyright
#alternative
# uv run ty check

test:
	uv run pytest -q

setup:
	uv sync
	@if [ -z "$$(git config --get core.hooksPath)" ]; then \
		git config --local core.hooksPath .githooks; \
	fi
