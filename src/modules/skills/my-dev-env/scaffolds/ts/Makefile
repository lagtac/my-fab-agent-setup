.PHONY: check lint format typecheck test setup

check: lint typecheck test

lint:
	pnpm exec oxlint .
	pnpm exec oxfmt --check .

format:
	pnpm exec oxfmt .

typecheck:
	pnpm exec tsc --noEmit

test:
	pnpm exec vitest run

setup:
	pnpm install
	@if [ -z "$$(git config --get core.hooksPath)" ]; then \
		git config --local core.hooksPath .githooks; \
	fi
