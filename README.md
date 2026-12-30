# my-fab-agent-setup

The source of my agent configuration: a corpus of rules, agents, commands, and
skills, plus the `fab` CLI that composes a selection of them into the layouts
OpenCode and Claude Code expect.

## What it does

- `src/modules/` holds the canonical corpora — `rules/` (core, contexts,
  engineering, languages), `agents/`, `commands/`, and `skills/` — plus
  `_harnesses/<harness>/` for each harness's config, `fab.json` adapter
  manifest, and plugins.
- `src/profiles/` holds flat fab profiles (`global/`, `contexts/`, `examples/`)
  that select modules by path.
- `src/fab/` is the `fab` CLI (stdlib-only Python, ≥ 3.11). It merges config
  layers, resolves profile references, composes rules into one instruction file
  per harness, and installs (copy by default, `--link` for non-rule artifacts)
  the selected artifacts into the chosen harnesses, reconciling against
  recorded install state. Harnesses come from `--harness` or the optional
  `[config] default_harnesses` list; an explicit `--harness` replaces the
  defaults, and a run fails only when neither selects a harness. `--rules`,
  `--agents`, `--commands`, `--skills`, `--assets`, and `--all` limit a run to
  selected artifact kinds; unselected kinds and their state records stay
  untouched, and legacy state records without a recorded kind are left alone
  during partial runs.
- `src/config/fab.conf.toml` is the canonical global config, symlinkable to
  `~/.config/fab/`; its `default_harnesses` line is commented out and unset.

## Install

```sh
pipx install .               # recommended: isolated venv, `fab` on your PATH
# or, with just pip:
python3 -m pip install --user .
```

Then run `fab --help`. The full walkthrough (config symlink, global install,
project install) is in [docs/fab/getting-started.md](docs/fab/getting-started.md).

## Development

```sh
make setup  # uv sync: install dependencies and dev tools
make check  # lint + typecheck + test
```

`nix develop` is optional: it provides the system tools (git, gawk, ripgrep);
Python and the dev tools come from uv. Run `make setup` inside the shell. The
global pre-commit hook runs `make lint` through `.githooks/pre-commit`; the
global pre-push hook runs `make check` through `.githooks/pre-push`.

Run `fab` without installing it (development only):

```sh
uv run fab --help
```

or via the flake:

```sh
nix run .#fab -- --help
```

## Documentation

- `docs/fab/` — the `fab` CLI, read in order:
  - `getting-started.md` — end-to-end setup and daily use.
  - `concepts.md` — config, profiles, install modes, and reconciliation.
  - `schema.md` — the full fab-file (profile) schema.
  - `contexts.md` — the context profiles and how to apply them.
  - `editing.md` — how to edit rule modules and profiles.
  - `architecture.md` — how `src/fab/` is structured and how it composes and installs.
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
