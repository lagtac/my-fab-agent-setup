# my-agent-skills

This repo is the source of my agent configuration. Shared content lives in `src/`. Each harness's adapter and plugins live in `src/_harnesses/<harness>/`.

## Layout

- `src/skills/`, `src/commands/`, `src/agents/` — canonical corpora shared by every harness.
- `src/rules/` — global rule modules, including context modules under `src/rules/contexts/`; `src/profiles/` selects them as ordered profiles.
- `src/_harnesses/` — one directory per harness, holding that harness's config, links manifest, and plugins.
- `src/experiments/` — unloaded experiments kept for reference.
- `build/` — generated composed configuration committed to git; do not edit by hand.
- `docs/` — repo-local docs, including the generated skills audit.
- `scripts/` — repo-local maintenance scripts, such as `skills_audit.py`, `build_config.py`, and `link_config.py`.
- `tests/` — repo-local tests.

## Commands

- `nix develop` — enter the dev shell with Python and the documented tools.
- `nix flake check` — run all checks (`tests`, `skills-audit`, and `config-drift`); the done check.
- `python3 -m unittest discover -s tests -v` — run the unit tests.
- `python3 scripts/build_config.py` — regenerate the composed files under `build/`.
- `python3 scripts/build_config.py --check` — check generated outputs for drift.
- `python3 scripts/link_config.py opencode claude` — symlink built instruction files into the named harness roots.
- `python3 scripts/skills_audit.py --check --root src/skills` — check the skill corpus.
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
