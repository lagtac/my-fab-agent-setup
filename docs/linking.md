# Installing configuration with fab

`fab` composes selected agent artifacts (rules, agents, commands, skills,
harness assets) from a profile into harness layouts, in one command. A fab file
works as a config layer or a composable profile; a project either copies a
profile as `fab.toml` or references profiles from a shared collection.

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

Scope is explicit: `--scope project` (default) installs into the project
(`--output .`), `--scope global` installs into the harness global root and is
limited to one harness per run. Project scope accepts multiple `--harness`.

## Reconciling

`fab` records what it installs under `~/.local/state/fab/`. Reruns update owned
targets, remove stale ones, and refuse to overwrite files you modified unless
`--force` is given. Exit codes: `0` success, `2` input or usage error, `1` write
conflict.

## Fresh machine

1. Clone this repo under `~/workspace/projects/my-fab-agent-setup`.
2. `ln -s ~/workspace/projects/my-fab-agent-setup/src/config/fab.conf.toml ~/.config/fab/fab.conf.toml`
3. `fab --scope global --harness opencode copy` (or `nix run .#fab -- --scope global --harness opencode copy`).
4. `nix flake check` to verify the unit tests and skills audit.
