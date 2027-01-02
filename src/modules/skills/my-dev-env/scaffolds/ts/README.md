# TypeScript project

pnpm + oxc (oxlint + oxfmt) + tsc + vitest.

## Setup

    make setup          # pnpm install: installs locked deps and dev tools;
                        # sets repo-local core.hooksPath when none is effective

Rename `name` in `package.json` first if this is a copy of the template.
Adjust `tsconfig.json` (NodeNext vs. bundler) to your target.
Set `modules_prefix` in `fab.toml` to your fab checkout, then run
`fab --harness opencode copy` to compose the agent rules.
With nix: `nix develop` first for the system tools, then `make setup` inside it.

## Commands

    make check          # the gate: lint + typecheck + test
    make lint           # oxlint . (lint) + oxfmt --check . (format check)
    make format         # oxfmt . (autofix)
    make typecheck      # tsc --noEmit
    make test           # vitest run

The pre-commit hook runs `make lint` only; the pre-push hook and CI run `make check`.
