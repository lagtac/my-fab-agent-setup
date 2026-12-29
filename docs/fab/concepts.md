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

Fab files stack as layers. Normally the discovered global config and project
config merge into the base, with the project config overriding keys it defines.
`--config FILE` bypasses discovery and uses `FILE` as the base instead. A
positional `PROFILE` layers on top of whichever base was resolved — including
one chosen with `--config`.

| Invocation | Effective layers |
| --- | --- |
| `fab … install` | discovered global config → discovered project config |
| `fab --config FILE … install` | `FILE` only, as the base |
| `fab … install PROFILE` | discovered global config → discovered project config → `PROFILE` |
| `fab --config FILE … install PROFILE` | `FILE` → `PROFILE` |

Merge is override-by-key: a list present in a later layer replaces the earlier
list, `assets` entries merge per harness, and absent keys inherit from the
earlier layer. A `PROFILE` that sets `rules` therefore replaces inherited
`rules`; list every rule you want, or reference profiles from its `profiles`
list.

Harness selection layers the same way. `[config] default_harnesses` is an
optional list of harness names used when `--harness` is absent. Leaving the key
unset is valid config; an explicit `--harness` replaces the defaults entirely
rather than appending to them, and a run fails with an input error only when
neither `default_harnesses` nor `--harness` selects a harness. A later layer's
list replaces an earlier one, an absent key inherits, and
`default_harnesses = []` clears an inherited value.

```sh
# Discovered global + project config
fab --harness opencode install

# Explicit base only; ignores discovered configs
fab --config ./fab.conf.toml --harness opencode install

# Resolved base plus a one-off overlay
fab --harness opencode install \
    ~/workspace/projects/my-fab-agent-setup/src/profiles/contexts/coding.toml
```

The canonical config lives at `src/config/fab.conf.toml`; it supplies
`modules_prefix` and selects the default global profile, and leaves
`default_harnesses` commented out and unset. Symlink or copy it to
`~/.config/fab/fab.conf.toml` on a fresh machine; uncomment or set
`default_harnesses` there to omit `--harness` on routine runs.

## Install modes

`fab install` writes real files (copy) into the destination layout by default.
`--link` symlinks non-rule artifacts (agents, commands, skills, assets) to their
module sources. Rules are always composed and copied into the instruction
file's rules region, whether `--link` is given or not.

The composed instruction file is co-owned: fab writes its rules into a
marker-delimited **rules region** and preserves everything outside it. A fresh
install wraps the rules in the region; an existing file gets only the region
replaced, or the region appended when the markers are absent.

Scope is explicit: `--scope project` (default) installs into the project
(`--output .`), while `--scope global` installs each selected harness into its
own resolved global root. Both scopes accept multiple `--harness` in one run.
In global scope, `--output DIR` is allowed only when exactly one harness is
selected; with more than one harness it is an input error, and in project scope
it overrides the shared output root. Scope changes only the destination and
harness layout, not config discovery:
when `--scope global` runs from a directory with a `fab.toml`, that project
config is still layered into the global install, so pass `--config` (for
example `--config ~/.config/fab/fab.conf.toml`) or run outside the project.

## Kind selection

`install` accepts boolean kind flags: `--rules`, `--agents`, `--commands`,
`--skills`, and `--assets`. Multiple specific flags combine as a union.
`--all` selects every kind and cannot be combined with a specific flag (a usage
error, exit 2); omitting every kind flag is equivalent to `--all`. There is no
`--profiles` kind.

A partial run synchronizes only the selected kinds. Unselected kinds'
installed files, state records, and validation are untouched, and stale cleanup
considers only selected kinds. Selected kinds reconcile as usual, including the
rules region replace and empty-rules strip behavior and assets limited to the
selected harnesses.

Install state records each target's kind. Legacy records from older fab
versions have no recorded kind: they are excluded from stale removal during a
partial selection, remain eligible under a full selection (`--all` or no kind
flag), and gain a kind when their target is reinstalled or updated.

## Reconciling

`fab` records what it installs under `~/.local/state/fab/`. Reruns update owned
targets, remove stale ones, and refuse to overwrite files you modified unless
`--force` is given. Exit codes: `0` success, `2` input or usage error, `1` write
conflict.

For the instruction file, fab owns only the rules region. Edits to prose outside
the region survive a rerun. Edits inside it are refused unless `--force`.
Deleting the markers by hand re-appends the region on the next run. Set
`rules = []` in the profile to remove fab's rules. fab then strips the region
and removes the whole file only when no prose remains.

## Fresh machine

1. Clone this repo under `~/workspace/projects/my-fab-agent-setup`.
2. `cd ~/workspace/projects/my-fab-agent-setup && pipx install .` (or
   `python3 -m pip install --user .`) to get the `fab` command.
3. `ln -s ~/workspace/projects/my-fab-agent-setup/src/config/fab.conf.toml ~/.config/fab/fab.conf.toml`
4. `fab --config ~/.config/fab/fab.conf.toml --scope global --harness opencode install`.
5. Verify with `python3 -m unittest discover -s tests -v` and
   `python3 scripts/skills_audit.py --check --root src/modules/skills`.
