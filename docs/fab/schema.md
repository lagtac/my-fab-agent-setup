# Fab file schema

A **fab file** is a flat TOML or JSON document. One schema serves two roles: a
**config** (loaded by discovery or `--config`) and a **profile** (a composable
unit). A profile's primary content is its own lists — **rules** first, then
agents, commands, skills, and assets — written directly under the matching
top-level keys. A `profiles` reference is a secondary shortcut that pulls in
other profiles. This page is the full reference; the terms are defined in
`../../GLOSSARY.md`.

## Top-level keys

| Key | Type | Meaning |
| --- | --- | --- |
| `rules` | list of strings | Rule module paths, composed into the instruction file. The primary content of a profile. |
| `agents` | list of strings | Agent module paths. |
| `commands` | list of strings | Command module paths. |
| `skills` | list of strings | Skill module paths. |
| `assets` | table | Per-harness asset paths. |
| `config` | table | Holds `modules_prefix` and `default_harnesses`. |
| `profiles` | list of strings | Secondary: paths to other fab files, composed before this file's own lists. |

Any other top-level key is an input error. The old `[profile.*]` wrapper form
is rejected: fab files are flat. List values must be lists of strings;
`config` and `assets` must be tables.

## `config`

```toml
[config]
modules_prefix = "~/workspace/projects/my-fab-agent-setup/src/modules"
default_harnesses = ["opencode"]
```

- `modules_prefix` is a string with no default. It must be set somewhere in
  the effective config or a selected profile, or the run fails.
- It resolves relative to the file that declares it; `~` expands and absolute
  paths stay absolute. Referenced profiles inherit the resolved value unless
  they override it in their own `[config]`.
- `default_harnesses` is an optional list of harness names used when
  `--harness` is absent. The key may be omitted; a fab file without it is
  valid config. An explicit `--harness` replaces the defaults entirely rather
  than appending to them. A run fails with an input error only when neither
  `default_harnesses` nor `--harness` selects a harness. Harness names are
  validated by loading their adapter manifests, so an unknown name fails with
  the unknown-harness error.
- `default_harnesses` follows the list merge rule: a later layer's present
  list replaces an earlier one, an absent key inherits, and
  `default_harnesses = []` clears an inherited value. The canonical global
  config leaves the key commented out and unset.

## `rules`, `agents`, `commands`, `skills`

These are the profile's own content, written directly. **Rules are the primary
working material**; agents, commands, and skills are optional additions. Each
is a list of module paths, relative to `modules_prefix`:

```toml
rules    = ["rules/core/identity.md"]
agents   = ["agents/reviewer.md"]
commands = ["commands/commit.md"]
skills   = ["skills/my-setup-project-memory/"]
```

- A path may name a file or a directory; it resolves relative to
  `modules_prefix`, with `~` and absolute paths allowed.
- Order is preserved. Rules are concatenated in order into the harness
  instruction file; the other kinds install in order.
- A later layer's list replaces an earlier list, so `rules = []` clears
  inherited rules.
- Resolved sources are deduplicated per kind, keeping the first occurrence.

## `profiles`

A **secondary** shortcut: a list of paths to other fab files, resolved relative
to the file that declares them (`~` and absolute paths allowed; `.toml` by
default, `.json` by suffix):

```toml
profiles = [
  "~/workspace/projects/my-fab-agent-setup/src/profiles/global/default.toml",
  "~/workspace/projects/my-fab-agent-setup/src/profiles/contexts/coding.toml",
]
```

Use it to reuse a ready-made set rather than list every module. Referenced
profiles compose first, in order, recursively; this file's own lists then
append. A profile reached more than once composes once; a reference cycle is an
input error with the chain shown.

## `assets`

Maps a harness name to a list of asset paths, relative to that harness's
assets root (`<modules_prefix>/_harnesses/<harness>/`):

```toml
[assets]
opencode = ["opencode.json", "cli.json"]
claude   = []
```

Only the entries for the selected harnesses (those given with `--harness`, or
`[config] default_harnesses` when `--harness` is absent) are validated and
installed; entries for other harnesses are ignored.

## Install kind selection

`install` accepts boolean kind flags: `--rules`, `--agents`, `--commands`,
`--skills`, and `--assets`. Specific flags combine as a union. `--all` selects
every kind and is mutually exclusive with the specific flags (a usage error,
exit 2). Passing no kind flag is equivalent to `--all`. There is no
`--profiles` kind: a profile is a composition input, not an installed artifact
kind.

A run synchronizes only the selected kinds. Selected kinds are fully
reconciled, including removal of stale targets of those kinds; unselected
kinds' installed files, state records, and module validation are left
untouched. Install state records each target's kind. Legacy records written
before kind tracking are excluded from stale removal during partial selection,
remain eligible under a full selection, and gain a kind when their target is
reinstalled.

## Layering and merging

Fab files stack as layers. With `--config FILE`, that file is the base layer
and discovery is bypassed; a positional `PROFILE` layers on top of it. Without
`--config`, the discovered global config and project config form the base
first, and a positional `PROFILE` layers on top of them.

| Invocation | Effective layers |
| --- | --- |
| no `--config`, no `PROFILE` | discovered global config → discovered project config |
| `--config FILE` | `FILE` only, as the base |
| `--config FILE PROFILE` | `FILE` → `PROFILE` |
| `PROFILE` | discovered global config → discovered project config → `PROFILE` |

Merge is override-by-key: a list present in a later layer (including
`default_harnesses` under `[config]`) replaces the earlier list, `assets`
entries merge per harness, and absent keys inherit. A `PROFILE` that omits
`modules_prefix` (or any other key) inherits it from the resolved base.

## Formats

TOML is the default. A file whose name ends in `.json` is parsed as JSON with
the same structure.

## Examples

A project profile authored directly — rules first, then an agent, a command, a
skill, and harness assets. List keys come before the `[config]` and `[assets]`
tables:

```toml
rules    = ["rules/core/identity.md", "rules/contexts/engineering.md", "rules/core/terminal.md"]
agents   = ["agents/reviewer.md"]
commands = ["commands/commit.md"]
skills   = ["skills/my-coding/", "skills/my-setup-project-memory/"]

[config]
modules_prefix = "~/workspace/projects/my-fab-agent-setup/src/modules"

[assets]
opencode = ["opencode.json"]
```

The same profile using a `profiles` reference as a shortcut for the ready-made
rules, still appending its own:

```toml
profiles = [
  "~/workspace/projects/my-fab-agent-setup/src/profiles/global/default.toml",
]

rules    = ["rules/contexts/engineering.md", "rules/core/terminal.md"]
agents   = ["agents/reviewer.md"]
skills   = ["skills/my-coding/", "skills/my-setup-project-memory/"]

[config]
modules_prefix = "~/workspace/projects/my-fab-agent-setup/src/modules"

[assets]
opencode = ["opencode.json"]
```
