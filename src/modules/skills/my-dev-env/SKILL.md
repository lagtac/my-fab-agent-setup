---
name: my-dev-env
description: >
  Set up a project's dev environment, tooling, and check layer by stack. Trigger
  on "set up the dev environment", "set up tooling", or a nix + language mix.
  One owner per resource: the language toolchain owns the interpreter and deps;
  nix keeps system tools and packaging; the Makefile owns the check verbs.
disable-model-invocation: true
---

# Set up the dev environment

Decide the tooling for the stack, then apply it.

## The rule

Every resource — toolchain, dependencies, dev tools — has one **single source of
truth**. Default that owner to the language's own toolchain; nix keeps only what
the toolchain can't provide. Two managers for one resource is the failure mode;
its symptom is a stale `PYTHONPATH` or `NODE_PATH` leaking the wrong layer.

nix may *delegate* to the toolchain (`uv sync` in a `shellHook`); it never
*re-implements* it (`python3Packages.*`, `nodePackages.*` for the project's own
deps). Delegation keeps one owner; re-implementation creates two.

Resolution is a cascade, not a flat `PATH`: the project runner (`pnpm exec`,
`uv run`, `make`) first, then the `nix develop` shell, then the `nix profile`.
An earlier layer wins; a later layer is only a fallback.

## Decide

1. Name the stack — which language, and is nix present (`flake.nix`, `.envrc`,
   NixOS)?
2. Pick one owner per resource from the table.
3. Apply the nix boundary: the dev shell lists only what the toolchain can't
   provide, and no cross-layer `PYTHONPATH` / `NODE_PATH` survives.

## Pick the owner

| Stack | Toolchain + deps owner | nix keeps |
| --- | --- | --- |
| Python | uv — `.python-version`, `pyproject.toml`, `uv.lock` | — |
| TypeScript | corepack/pnpm (or npm/bun) + a Node version manager + lockfile | — |
| nix only | nix | everything — a byte-identical env, or a stack with no standard manager (C/C++) |
| nix + Python | uv | system tools, native libs, packaging |
| nix + TypeScript | the JS toolchain | system tools, native-module deps, packaging |

## Pick the checks

The check layer follows the same one-owner rule. The `Makefile` is the single
entry point — no second command runs a check. Scaffolds live in `scaffolds/`
next to this `SKILL.md` (`python/`, `ts/`); copy one — including its hidden
`.githooks/` directory and executable bits — to start a project. Each ships a
`flake.nix` dev shell for the nix variant (see "The nix boundary").

| Stack | Lint + format | Types | Tests | Entry point |
| --- | --- | --- | --- | --- |
| Python | ruff | pyright | pytest | `make check` |
| TypeScript | oxlint + oxfmt | tsc --noEmit | vitest | `make check` |

Verbs, same shape in every repo:

- `make check` — the gate: lint + typecheck + test. CI runs this.
- `make lint` — fast checks only. The pre-commit hook runs this.
- `make format` — autofix; run before committing, never in CI or the hook.

Run checks through the project runner, never a bare tool name: a bare `tsc` or
`oxlint` resolves against `PATH` and hits the global layer, skipping the
project's locked version.

Versions come from the lockfile (`uv.lock`, `pnpm-lock.yaml`), never a global
install. nix keeps no linter or formatter for the project's own code.

The pre-commit hook runs `make lint` only; the pre-push hook runs `make check`.
Both live in the repo as `.githooks/pre-commit` and `.githooks/pre-push`, so
tooling hooks stay separate from any global policy hooks. `make setup` applies
the repo-local fallback below when no effective `core.hooksPath` is set, so
fresh clones without a global dispatcher get hooks automatically.

### Install the hooks

Works in any repo location; never assume a workspace directory.

1. Check that `.githooks/pre-commit` and `.githooks/pre-push` exist and are
   executable. If either is missing or not executable, stop and tell the user
   to copy both from the skill's `scaffolds/<stack>/.githooks/` and make them
   executable; do not write hook contents yourself.
2. Resolve the effective hooks path from the repo root:
   `git config --show-origin --get core.hooksPath`.
   - If set: verify the directory exists and dispatches to the repo's
     `.githooks/` hooks. Rely on it and do not set a repo-local override. Stop
     and report if it is missing or does not dispatch.
   - If unset: set the repo-local fallback
     `git config --local core.hooksPath .githooks`.
3. Never modify global git config. A machine-level dispatcher (for example via
   `includeIf`) is optional environment policy; the repo-local fallback is the
   default.

## Record the check contract in AGENTS.md

The skill runs once; later sessions need the rule in the project's agent
instructions (`AGENTS.md`, or `CLAUDE.md` for Claude Code). Ensure they carry
the check-layer section: `make format` before committing, `make check` before
done. Take the wording from `rules/tooling/check-layer.md` when reachable via
`fab.toml`'s `modules_prefix` — match the module, don't paraphrase.

If the project composes instructions via fab, ensure
`rules/tooling/check-layer.md` is listed in `fab.toml` and that the project's
normal compose flow has regenerated the instruction file; don't invoke fab from
the skill. Otherwise append the section to the existing instruction file,
leaving its content intact and skipping if the section is already present.

## The nix boundary

Shared shape for nix + Python and nix + TypeScript:

- `devShell` packages list only what the toolchain can't provide — git, ripgrep,
  gawk, native libs. The toolchain provides the interpreter, deps, dev tools.
- `shellHook` clears the leak (`unset PYTHONPATH`, `unset NODE_PATH`) and, for
  one-command onboarding, delegates (`uv sync`, `pnpm install`).
- `nix build` / `nix run` package and install the artifact — nix's retained value.
- The done check runs under the toolchain (`uv run …`, `pnpm …`); `nix flake
  check` validates packaging only, because the sandbox can't run the toolchain
  (no network, read-only source).

## Catch double ownership

A dev shell listing the language's package set for the project's own deps, or a
`PYTHONPATH` / `NODE_PATH` / `NIX_LDFLAGS` pointing at the wrong layer. Fix by
removing the wrong owner, not by patching the path.

For checks: a second entry point — `package.json` scripts duplicating the
`Makefile` verbs — or a linter installed globally instead of via the lockfile.
Fix by removing the second owner.
