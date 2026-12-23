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
- `uv sync` — create/update `.venv` and install the dev tools (ruff, debugpy);
  no nix required.
- `uv run ruff check .` / `uv run ruff format .` — lint / format the Python.
- `nix develop` — enter the dev shell with the documented tools (Python is
  uv-managed).
- `nix flake check` — validate the flake and packaging (no Python tests; those
  run under uv).
- `uv run python -m unittest discover -s tests -v` — run the unit tests.
- `fab --scope global --harness opencode install` — compose and install the global
  config.
- `nix run .#fab -- --scope global --harness opencode install` — run the packaged
  `fab` CLI.
- `uv run python scripts/skills_audit.py --check --root src/modules/skills` —
  check the skill corpus.
- `nix run .#skills-audit -- <args>` — run the audit script from the flake.
- `nix fmt` — format Nix files.

## Git

- Use Conventional Commits: `type(scope): lowercase summary`, for example `feat(src): add the global3 rules and review command`.
- Common types are `feat`, `fix`, `refactor`, `docs`, and `chore`. The scope names the affected area, such as `src`, `harness`, `scripts`, `tests`, `skills`, `adr`, or `spec`.
- Write the summary in the imperative, present tense, with no trailing period.
- Keep one logical change per commit; commit regenerated skills audits separately.

## Agent skills

### Issue tracker

Issues live as markdown files under `.scratch/<feature>/` in this repo. See `docs/agents/issue-tracker.md`.

### Triage labels

The default five triage roles keep their names: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
