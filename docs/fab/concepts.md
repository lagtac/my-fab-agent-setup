# Concepts

`fab` composes selected agent artifacts (rules, agents, commands, skills,
harness assets) from a profile into harness layouts, in one command. A fab file
works as a config layer or a composable profile. A project profile is authored
directly: list its rules (and any agents, commands, skills, assets) under the
matching top-level keys, rules first. Referencing other profiles with
`profiles` is a secondary shortcut for reusing a ready-made set. The full fab
file schema is in `schema.md`.

## Config and profiles

- Global config: `~/.config/fab/fab.conf.toml` (or `fab.conf.json`).
- Project config: `./fab.toml` in the project directory.
- A positional `PROFILE` layers on top of the config.

The canonical config lives at `src/config/fab.conf.toml`; it supplies
`modules_prefix` and selects the default global profile. Symlink or copy it to
`~/.config/fab/fab.conf.toml` on a fresh machine.

## Install modes

- `fab --harness opencode copy` writes real files into the destination layout.
- `fab --harness opencode link` symlinks non-rule artifacts to their module
  sources and writes the composed instruction file as a regular file.

The composed instruction file is co-owned: fab writes its rules into a
marker-delimited **rules region** and preserves everything outside it. A fresh
install wraps the rules in the region; an existing file gets only the region
replaced, or the region appended when the markers are absent.

Scope is explicit: `--scope project` (default) installs into the project
(`--output .`), `--scope global` installs into the harness global root and is
limited to one harness per run. Project scope accepts multiple `--harness`.

## Reconciling

`fab` records what it installs under `~/.local/state/fab/`. Reruns update owned
targets, remove stale ones, and refuse to overwrite files you modified unless
`--force` is given. Exit codes: `0` success, `2` input or usage error, `1` write
conflict.

For the instruction file, fab owns only the rules region: edits to prose outside
the region are preserved on rerun, while edits inside it are refused unless
`--force`. Deleting the markers by hand re-appends the region on the next run.
To remove fab's rules, set `rules = []` in the profile and run fab; it strips
the region and removes the whole file only when no prose remains.

## Fresh machine

1. Clone this repo under `~/workspace/projects/my-fab-agent-setup`.
2. `cd ~/workspace/projects/my-fab-agent-setup && pipx install .` (or
   `python3 -m pip install --user .`) to get the `fab` command.
3. `ln -s ~/workspace/projects/my-fab-agent-setup/src/config/fab.conf.toml ~/.config/fab/fab.conf.toml`
4. `fab --scope global --harness opencode copy`.
5. Verify with `python3 -m unittest discover -s tests -v` and
   `python3 scripts/skills_audit.py --check --root src/modules/skills`.
