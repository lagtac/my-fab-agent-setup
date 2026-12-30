# my-agent-skills

This repo is the source of my agent configuration. Shared content lives in
`src/modules/`; each harness's adapter and plugins live in
`src/modules/_harnesses/<harness>/`. The `fab` CLI composes selected artifacts
into harness layouts.

## Layout

- `src/fab/` — the `fab` composition/install CLI (stdlib-only Python, >= 3.11).
- `src/modules/rules/` — global rule modules (core, contexts, engineering,
  languages).
- `src/modules/agents/`, `src/modules/commands/`, `src/modules/skills/` —
  canonical corpora shared by every harness.
- `src/modules/_harnesses/` — one directory per harness, holding that harness's
  config, `fab.json` adapter manifest, and plugins.
- `src/profiles/` — flat fab profiles (`global/`, `contexts/`) that select
  modules.
- `src/config/fab.conf.toml` — the canonical global config, symlinkable to
  `~/.config/fab/`.
- `docs/` — repo-local docs, including the generated skills audit.
- `scripts/` — repo-local maintenance scripts, such as `skills_audit.py`.
- `tests/` — repo-local tests.

## Commands

- `pipx install .` (or `python3 -m pip install --user .`) — install the `fab`
  command.
- `make setup` — `uv sync`: create/update `.venv` and install the dev tools
  (ruff, pyright, pytest); no nix required.
- `make format` — format the Python.
- `make lint` — lint the Python (the pre-commit hook runs this).
- `make typecheck` — run pyright.
- `make test` — run pytest.
- `make check` — the gate: lint + typecheck + test (the pre-push hook runs this).
- `nix develop` — enter the dev shell with the system tools (Python is
  uv-managed); run `make setup` inside it.
- `nix flake check` — validate the flake and packaging (no Python tests; those
  run through the Makefile).
- `uv run fab --harness opencode install` — compose this repo's project layout.
- `uv run fab --config ~/.config/fab/fab.conf.toml --scope global --harness opencode install` — compose the global layout.
- `nix run .#fab -- --config ~/.config/fab/fab.conf.toml --scope global --harness opencode install` — run the packaged `fab` CLI.
- `uv run python scripts/skills_audit.py --check --root src/modules/skills` —
  check the skill corpus.
- `nix run .#skills-audit -- <args>` — run the audit script from the flake.
- `nix fmt` — format Nix files.

Any change under `src/modules/` requires a `fab` install before you finish. Run
the project install for artifacts this repo installs, and run the global install
for global rules, agents, and harness assets.

## Agent skills

### Issue tracker

Issues live as markdown files under `.scratch/<feature>/` in this repo. See `docs/agents/issue-tracker.md`.

### Triage labels

The default five triage roles keep their names: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

<!-- fab:rules:start -->


# Python

The following apply when writing or editing Python.

## Language level

- **R113 Target the declared Python version.** Target the Python version the project declares; use its syntax and stdlib rather than backporting or holding back.
- **R114 Use pathlib for paths.** Use `pathlib` for paths, not `os.path` or string manipulation.
- **R115 Use f-strings.** Build strings with f-strings, not `%` or `.format()`.
- **R116 Use builtin generics.** Use `X | None` and `list[X]`/`dict[K, V]` builtin generics when the declared version supports them, instead of `Optional[X]`/`List[X]` from `typing`.

## Typing

- **R117 Annotate function signatures.** Annotate function signatures and public APIs; let obvious local inference stand.
- **R118 Model data with dataclasses.** Model structured data with `dataclasses`, `typing.NamedTuple`, or a schema library — not raw dicts and parallel lists.
- **R119 Use enum for fixed values.** Use `enum` for a fixed set of values instead of magic strings.

## Structure

- **R120 Guard entry points.** Guard executable entry points with `if __name__ == "__main__":`.
- **R121 Use context managers.** Manage resources with context managers (`with`) rather than manual open/close.
<!-- fab:rules:end -->

## Project memory

Four files record the project. Each answers one question:

- `ROADMAP.md`: where the project is going.
- `STATUS.md`: where it is now.
- `WORKLOG.md`: what happened, and why.
- `CHANGELOG.md`: what changed for users in each release.

### Route each fact

Write each fact to one file, and link it from the others.

| The fact                                              | File           | Skill                     | Written when                                     |
| ----------------------------------------------------- | -------------- | ------------------------- | ------------------------------------------------ |
| An initiative decision                                | `ROADMAP.md`   | `my-roadmap-management`   | agreed, reordered, or ships                      |
| A project status change (started, blocked, finished)  | `STATUS.md`    | `my-status`               | work starts, blocks, splits, lands, or closes    |
| The day's work, decisions, and handoffs               | `WORKLOG.md`   | `my-worklog`              | you log the day or a handoff                     |
| A user-visible change                                 | `CHANGELOG.md` | `my-changelog-management` | a user-visible change lands, or a release is cut |

When a request names no single file (for example, "update project memory"), update all four files, routing each fact to its file and leaving a file unchanged when nothing new belongs there. Asking which file stalls the common request.

A roadmap row is one initiative with one outcome and a spec link, or `no spec yet`. The issue tracker is separate; the project-memory skills do not read or modify it. The worklog records refactors, tests, lint, and internal docs when you log the day or a handoff.

`STATUS.md` is owned by `my-status`, which updates it directly when work starts, blocks, splits, lands, or closes. No other skill edits it.

### Read the present before you plan

Before you plan work in a project with a `STATUS.md`, read it. If it looks stale, refresh it with `my-status` first. A plan built on a stale view starts from work that is already done. Done when the plan starts from the current status.
