# my-fab-agent-setup

The source of my agent configuration: a corpus of rules, agents, commands, and
skills, plus the `fab` CLI that composes a selection of them into the layouts
OpenCode and Claude Code expect.

## What it does

- `src/modules/` holds the canonical corpora — `rules/` (core, contexts,
  engineering, languages), `agents/`, `commands/`, and `skills/` — plus
  `_harnesses/<harness>/` for each harness's config, `fab.json` adapter
  manifest, and plugins.
- `src/profiles/` holds flat fab profiles (`global/`, `contexts/`) that select
  modules by path.
- `src/fab/` is the `fab` CLI (stdlib-only Python, ≥ 3.11). It merges config
  layers, resolves profile references, composes rules into one instruction file
  per harness, and installs (`link` or `copy`) the selected artifacts into the
  chosen harnesses, reconciling against recorded install state.
- `src/config/fab.conf.toml` is the canonical global config, symlinkable to
  `~/.config/fab/`.

## Getting started

New machine or first install? Follow [docs/getting-started.md](docs/getting-started.md).

## Development

```sh
nix develop                              # dev shell (Python, git, ripgrep, …)
python3 -m unittest discover -s tests -v # unit tests
nix flake check                          # unit tests + skills audit
```

Run `fab` in development without installing it:

```sh
PYTHONPATH=src python3 -m fab --help
```

Or run the packaged CLI from the flake:

```sh
nix run .#fab -- --help
```

Install commands live in [docs/getting-started.md](docs/getting-started.md).

## Documentation

- `docs/getting-started.md` — end-to-end setup and daily use of `fab`.
- `docs/linking.md` — `fab` config, profiles, install modes, and reconciliation.
- `docs/fab-architecture.md` — how `src/fab/` is structured and how it composes
  and installs.
- `docs/editing-global-rules.md` — how to edit rule modules and profiles.
- `docs/rule-contexts.md` — the context profiles and how to apply them.
- `docs/skills/project-memory-skills.md` — the status/worklog/roadmap/changelog skills.
- `docs/agents/` — issue-tracker, triage-labels, and domain-doc conventions.
- `docs/adr/` — architecture decision records.
- `GLOSSARY.md` — the shared vocabulary, including the "fab configuration" terms.

## Specs and history

Specs and implementation tickets live under `.scratch/`. Status against the
current `fab` CLI:

- `.scratch/fab-cli/spec.md` — the spec `fab` was built from; implemented and
  covered by `tests/test_fab.py`.
- `.scratch/build-compose-config/spec.md` — **superseded by `fab`**. The old
  `scripts/build_config.py` + `scripts/link_config.py` pair, the committed
  `build/` outputs, and the Markdown profiles are gone.
- `.scratch/project-status-skills/spec.md` — **done**; the skills now install
  through `fab` rather than the removed `link_harnesses.py`.
- `.scratch/new-global-architecture/` — the parent architecture effort
  (`docs/plans/new-global-architecture.md`); its "config delivery" subsystem is
  now implemented by `fab`.

## Conventions

Conventional Commits, one logical change per commit. See `AGENTS.md` for the
agent-facing rules and `docs/agents/` for the tracker and domain conventions.
