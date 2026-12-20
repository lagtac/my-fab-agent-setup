# Getting started

Set up `fab` on a fresh machine and compose your agent configuration into
OpenCode and/or Claude Code.

## Prerequisites

- Nix with flakes enabled, or Python 3.11+.
- git.

## 1. Get the source

Clone this repo to the path the canonical config expects (or adjust the paths
in the config to match your clone location):

```sh
git clone git@github.com:lagtac/my-fab-agent-setup.git \
    ~/workspace/projects/my-fab-agent-setup
```

## 2. Run fab

Either via the flake:

```sh
cd ~/workspace/projects/my-fab-agent-setup
nix run .#fab -- --help
```

or in development with a local Python ≥ 3.11:

```sh
cd ~/workspace/projects/my-fab-agent-setup
PYTHONPATH=src python3 -m fab --help
```

## 3. Point fab at the canonical config

The canonical global config selects the default profile and the module prefix.
Symlink it (or copy it to customize):

```sh
mkdir -p ~/.config/fab
ln -s ~/workspace/projects/my-fab-agent-setup/src/config/fab.conf.toml \
      ~/.config/fab/fab.conf.toml
```

## 4. Install globally

Install the default profile into your harnesses' global layouts. `--scope
global` targets one harness per run, because each harness has a different
global root:

```sh
fab --scope global --harness opencode copy
fab --scope global --harness claude copy
```

- `copy` writes real files into the harness layout.
- `link` symlinks non-rule artifacts to their module sources and writes the
  composed instruction file as a regular file, so edits to source modules show
  up live.

The default profile selects only rules, so the above installs the composed
instruction file (`AGENTS.md` / `CLAUDE.md`). Add `agents`, `commands`,
`skills`, or `[assets]` to a profile to install those kinds too.

## 5. Install into a project

Inside a project, `fab` runs in project scope by default (output `.`). A
project opts in with a `fab.toml` that references profiles. For a coding
project that keeps the default universal rules and adds the coding context:

```toml
# fab.toml
profiles = [
  "~/workspace/projects/my-fab-agent-setup/src/profiles/global/default.toml",
  "~/workspace/projects/my-fab-agent-setup/src/profiles/contexts/coding.toml",
]
```

Then install:

```sh
cd /path/to/project
fab --harness opencode copy
```

`modules_prefix` is inherited from the canonical global config set up in step 3.
See `docs/rule-contexts.md` for a context-only setup and for combining contexts.

## 6. Verify

```sh
nix flake check
```

runs the unit tests and the skills audit.

## 7. Editing rules and profiles

Edit modules under `src/modules/` and profiles under `src/profiles/`, then
re-run `fab`. See `docs/editing-global-rules.md`.

## Troubleshooting

- Exit code `2` — usage, config, or input error (missing file, unknown harness,
  a cycle in profile references, …).
- Exit code `1` — a destination conflict or I/O failure. `fab` refuses to
  overwrite a target it does not own or one you modified since it was
  installed. Re-run with `--force` to override.
- Install state lives under `~/.local/state/fab/` (or `$XDG_STATE_HOME/fab/`);
  `fab` uses it to update and remove only what it owns, so deselected artifacts
  are cleaned up on rerun.
