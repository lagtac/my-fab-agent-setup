# my-agent-skills

This repo is the source of my agent configuration. Shared content lives in `global/`. Each harness's adapter and plugins live in `harnesses/<harness>/`.

## Layout

- `global/**` — shared, harness-agnostic content read by every harness. Each subdirectory contains `AGENTS.md`, and optionally `rules/`, `skills/`, `commands/`, `agents/`.
- `harnesses/` — one directory per harness, holding that harness's config files and plugins.
- `docs/` — repo-local docs, including the generated skills audit.
- `scripts/` — repo-local maintenance scripts, such as `skills_audit.py`.
- `tests/` — repo-local tests.

## Commands

- `nix develop` — enter the dev shell with Python and the documented tools.
- `nix flake check` — run all checks (`tests` and `skills-audit`); the done check.
- `python3 -m unittest discover -s tests -v` — run the unit tests.
- `python3 scripts/skills_audit.py --check --root global/global1/skills` — check the skill corpus.
- `nix run .#skills-audit -- <args>` — run the audit script from the flake.
- `nix fmt` — format Nix files.

## Git

- Use Conventional Commits: `type(scope): lowercase summary`, for example `feat(global): add the global3 rules and review command`.
- Common types are `feat`, `fix`, `refactor`, `docs`, and `chore`. The scope names the affected area, such as `global`, `harness`, `scripts`, `tests`, `skills`, `adr`, or `spec`.
- Write the summary in the imperative, present tense, with no trailing period.
- Keep one logical change per commit; commit regenerated skills audits separately.

## Agent skills

### Issue tracker

Issues live as markdown files under `.scratch/<feature>/` in this repo. See `docs/agents/issue-tracker.md`.

### Triage labels

The default five triage roles keep their names: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
