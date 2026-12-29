# Getting started

Set up `fab` on a fresh machine and compose your agent configuration into
OpenCode and/or Claude Code.

## Prerequisites

- Python 3.11+, with `pip` (or `pipx`).
- git.

Nix is optional; it's only needed for the `nix run` / `nix flake check`
shortcuts mentioned below.

## 1. Get the source

Clone this repo to the path the canonical config expects (or adjust the paths
in the config to match your clone location):

```sh
git clone git@github.com:lagtac/my-fab-agent-setup.git \
    ~/workspace/projects/my-fab-agent-setup
```

## 2. Install the CLI

`fab` is a stdlib-only Python package. Install it once and you get a `fab`
command on your `PATH` — no Nix and no `PYTHONPATH` needed. From the repo:

```sh
cd ~/workspace/projects/my-fab-agent-setup
pipx install .
```

If you don't have `pipx`, plain pip does the same thing:

```sh
python3 -m pip install --user .
```

`pipx` installs into an isolated venv; `pip install --user` puts `fab` in
`~/.local/bin`, so make sure that directory is on your `PATH` (run
`pipx ensurepath`, or add it to `~/.profile`). Verify:

```sh
fab --help
```

To pick up edits to the CLI itself while developing, install in editable mode
instead (`python3 -m pip install --editable .`). Edits to rules and profiles
need no reinstall — `fab` reads them from the repo checkout at run time.

With Nix, `nix run .#fab -- --help` also works, but Nix is optional.

## 3. Point fab at the canonical config

The canonical global config selects the default profile and the module prefix.
Its optional `default_harnesses` key stays commented out; symlink it (or copy
it to customize):

```sh
mkdir -p ~/.config/fab
ln -s ~/workspace/projects/my-fab-agent-setup/src/config/fab.conf.toml \
      ~/.config/fab/fab.conf.toml
```

## 4. Install globally

Install the default profile into your harnesses' global layouts. `--scope
global` installs each selected harness into its own resolved global root, so a
single run can target both harnesses:

```sh
fab --config ~/.config/fab/fab.conf.toml --scope global \
    --harness opencode --harness claude install
```

`default_harnesses` is optional: leaving it unset is valid config, and the run
fails with an input error only when neither `default_harnesses` nor `--harness`
selects a harness. Set `default_harnesses = ["opencode"]` in your config to
omit `--harness`; an explicit `--harness` replaces the configured defaults
rather than appending to them.

`--output DIR` overrides the destination in global scope only when exactly one
harness is selected; with more than one harness it is an input error.

`--scope global` changes only the destination and layout, not config discovery.
When `--scope global` runs from a directory containing a `fab.toml` (such as
this repo), pass `--config ~/.config/fab/fab.conf.toml` so the project config
is not layered into the global install; alternatively, run from outside any
project.

- By default, `install` writes real files into the harness layout.
- `--link` symlinks non-rule artifacts (agents, commands, skills, assets) to
  their module sources, so edits to source modules show up live. Rules are
  always composed and written as a regular instruction file.

The default profile selects only rules, so the above installs the composed
instruction file (`AGENTS.md` / `CLAUDE.md`). fab owns only the rules region of
that file, so hand-authored notes you add outside it survive each run. Add
`agents`, `commands`, `skills`, or `[assets]` to a profile to install those
kinds too.

To refresh only one kind of artifact, pass its kind flag: `--rules`,
`--agents`, `--commands`, `--skills`, or `--assets`. Specific flags combine as
a union, `--all` selects every kind and cannot be combined with a specific
flag, and omitting all kind flags is equivalent to `--all`:

```sh
fab --harness opencode install --skills
```

A partial run leaves unselected kinds' installed files, state records, and
validation untouched; stale cleanup removes only stale targets of the selected
kinds. Legacy install records from older fab versions have no recorded kind:
they are skipped during partial cleanup, stay eligible under a full selection
(`--all` or no kind flag), and gain a kind when their target is reinstalled.

## 5. Install into a project

Inside a project, `fab` runs in project scope by default (output `.`). A
project opts in with a `fab.toml` that selects the artifacts it wants.

A profile's working material is **rules** — write your own rule files and list
them directly under `rules`. Agents, commands, and skills come after, and
`assets` maps harness files. This direct style is the primary way to author a
project profile:

```toml
# fab.toml
rules = [
  "rules/core/identity.md",
  "rules/core/critical-thinking.md",
  "rules/core/communication.md",
  "rules/core/git.md",
  "rules/contexts/engineering.md",
  "rules/core/terminal.md",
  # your own rules, e.g. "rules/my-project.md"
]
skills = [
  "skills/my-coding/",
]
```

Then install:

```sh
cd /path/to/project
fab --harness opencode install
```

`modules_prefix` is inherited from the canonical global config set up in step 3,
so the `rules` paths resolve against it.

To use one explicit fab file instead of discovery, pass `--config FILE`; it
becomes the base and ignores `~/.config/fab/fab.conf.toml` and the project
`fab.toml`:

```sh
fab --config ~/workspace/projects/my-fab-agent-setup/src/config/fab.conf.toml \
    --scope global --harness opencode install
```

A positional `PROFILE` layers on top of the resolved base (including one chosen
with `--config`). Keys the profile defines override the base, and keys it omits
inherit:

```sh
# One-off overlay on the discovered/project config
fab --harness opencode install \
    ~/workspace/projects/my-fab-agent-setup/src/profiles/contexts/coding.toml

# Overlay on an explicit base
fab --config ./fab.conf.toml --harness opencode install \
    ~/workspace/projects/my-fab-agent-setup/src/profiles/contexts/coding.toml
```

A profile that sets `rules` replaces inherited `rules`; include every module
you want, or use a `profiles` reference to compose multiple sets.

Referencing whole profiles with `profiles` is a secondary shortcut — handy when
you want to reuse a ready-made set without listing each module. To keep the
default universal rules and add the coding context in one go:

```toml
# fab.toml
profiles = [
  "~/workspace/projects/my-fab-agent-setup/src/profiles/global/default.toml",
  "~/workspace/projects/my-fab-agent-setup/src/profiles/contexts/coding.toml",
]
```

See `schema.md` for every top-level key and `contexts.md` for the context rules.

## 6. Verify

From the repo, run the unit tests and the skills audit:

```sh
cd ~/workspace/projects/my-fab-agent-setup
python3 -m unittest discover -s tests -v
python3 scripts/skills_audit.py --check --root src/modules/skills
```

`nix flake check` validates the Nix packaging only; it no longer runs the tests.

## 7. Editing rules and profiles

Edit modules under `src/modules/` and profiles under `src/profiles/`, then
re-run `fab`. See `editing.md`.

## Troubleshooting

- `fab: command not found` — the script landed somewhere not on your `PATH`.
  Run `pipx ensurepath` (pipx) or add `~/.local/bin` to `PATH` (pip `--user`),
  or install inside a virtualenv you've activated.
- Exit code `2` — usage, config, or input error (missing file, unknown harness,
  a cycle in profile references, …).
- Exit code `1` — a destination conflict or I/O failure. `fab` refuses to
  overwrite a target it does not own or one you modified since it was
  installed. Re-run with `--force` to override.
- Install state lives under `~/.local/state/fab/` (or `$XDG_STATE_HOME/fab/`);
  `fab` uses it to update and remove only what it owns, so deselected artifacts
  are cleaned up on rerun.
