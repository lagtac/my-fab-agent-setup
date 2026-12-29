# Contexts

Context profiles apply to one kind of project. They live under
`src/profiles/contexts/` and select the modules for that kind — usually rule
modules under `src/modules/rules/contexts/`, and for coding also the `my-coding`
skill. They do not load automatically; a project opts in by listing the context
modules in its `fab.toml`.

Pick the file that matches the project:

- `src/profiles/contexts/coding.toml` — applications, services, and small scripts.
- `src/profiles/contexts/research.toml` — research tasks.
- `src/profiles/contexts/writing.toml` — writing tasks.

## Applying a context

The primary way is to list the context's rule modules directly under `rules`,
and its skills under `skills`, alongside your other modules:

```toml
rules = [
  "rules/core/identity.md",
  "rules/contexts/engineering.md",
  "rules/core/terminal.md",
]
skills = [
  "skills/my-coding/",
]
```

Each context profile is just a small set of modules (for example the coding
profile selects `rules/contexts/engineering.md`, `rules/core/terminal.md`, and
the `my-coding` skill), so referencing the profile is a secondary shortcut that
saves spelling the module paths:

```toml
profiles = [
  "~/workspace/projects/my-fab-agent-setup/src/profiles/contexts/coding.toml",
]
```

To keep the default universal rules and add a context in one step, list both
profiles:

```toml
profiles = [
  "~/workspace/projects/my-fab-agent-setup/src/profiles/global/default.toml",
  "~/workspace/projects/my-fab-agent-setup/src/profiles/contexts/coding.toml",
]
```

Then install from the project directory:

```sh
fab --harness opencode install
```

`rules` and `profiles` in a later layer replace any earlier list of the same
key, so list everything you want when overriding. With no global config, the
project's `fab.toml` must also set `modules_prefix`:

```toml
[config]
modules_prefix = "~/workspace/projects/my-fab-agent-setup/src/modules"
```

## More than one context

A project that spans two kinds, such as a coding project with a docs site, can
list both contexts' modules directly (under `rules`, and under `skills` for a
skill such as `my-coding`) or list both context profiles in one `profiles`
array. The composed instruction file (`AGENTS.md` for OpenCode, `CLAUDE.md` for
Claude Code) then carries both rule sets in order, and the selected skills are
installed alongside it.

## Language rules

Language rules live in `src/modules/rules/languages/` (`py.md`, `ts.md`) and
carry per-language conventions — style, typing, structure. They never name a
linter or formatter: tool choice has one owner (the scaffold's `Makefile` and
the `my-dev-env` skill), and repeating it here would split that owner.

They opt in exactly like contexts — list the module directly, or reference the
one-line profile in `src/profiles/languages/`:

```toml
rules = ["rules/contexts/engineering.md", "rules/core/terminal.md", "rules/languages/py.md"]
```

## Tooling rules

Tooling rules live in `src/modules/rules/tooling/` and carry the check-layer
convention — the `make` verbs a scaffolded project exposes, with the `Makefile`
owning what each verb runs. Opt in by listing the module:

```toml
rules = ["rules/contexts/engineering.md", "rules/core/terminal.md", "rules/tooling/check-layer.md"]
```
