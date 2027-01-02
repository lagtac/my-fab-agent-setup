# Python project

uv + ruff + pyright + pytest.

## Setup

    make setup          # uv sync: installs deps and dev tools, writes uv.lock;
                        # sets repo-local core.hooksPath when none is effective

Rename `name` in `pyproject.toml` first if this is a copy of the template.
Set `modules_prefix` in `fab.toml` to your fab checkout, then run
`fab --harness opencode copy` to compose the agent rules.
With nix: `nix develop` first for the system tools, then `make setup` inside it.

## Commands

    make check          # the gate: lint + typecheck + test
    make lint           # ruff check
    make format         # ruff format (autofix)
    make typecheck      # pyright
    make test           # pytest

The pre-commit hook runs `make lint` only; the pre-push hook and CI run `make check`.
