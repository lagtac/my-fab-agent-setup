# Rule contexts

Context rules apply to one kind of project. They live under
`src/modules/rules/contexts/`, and each context profile under
`src/profiles/contexts/` selects its module. They do not load automatically; a
project opts in by listing the context module in its `fab.toml`.

Pick the file that matches the project:

- `src/profiles/contexts/coding.toml` — applications, services, and small scripts.
- `src/profiles/contexts/research.toml` — research tasks.
- `src/profiles/contexts/writing.toml` — writing tasks.

## Applying a context

The primary way is to list the context's rule module directly under `rules`,
alongside your other rules:

```toml
rules = [
  "rules/core/identity.md",
  "rules/contexts/engineering.md",
  "rules/contexts/coding.md",
]
```

Each context profile is just a small `rules` list (for example the coding
profile selects `rules/contexts/engineering.md` and
`rules/contexts/coding.md`), so referencing the profile is a secondary shortcut
that saves spelling the module paths:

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
list both context modules directly under `rules` (or both context profiles in
one `profiles` array). The composed instruction file (`AGENTS.md` for OpenCode,
`CLAUDE.md` for Claude Code) then carries both contexts in order.

## Language rules

Language rules live in `src/modules/rules/languages/` (`py.md`, `ts.md`) and
carry per-language conventions — style, typing, structure. They never name a
linter or formatter: tool choice has one owner (the scaffold's `Makefile` and
the `my-dev-env` skill), and repeating it here would split that owner.

They opt in exactly like contexts — list the module directly, or reference the
one-line profile in `src/profiles/languages/`:

```toml
rules = ["rules/contexts/engineering.md", "rules/contexts/coding.md", "rules/languages/py.md"]
```

## Tooling rules

Tooling rules live in `src/modules/rules/tooling/` and carry the check-layer
convention — the `make` verbs a scaffolded project exposes, with the `Makefile`
owning what each verb runs. Opt in by listing the module:

```toml
rules = ["rules/contexts/engineering.md", "rules/contexts/coding.md", "rules/tooling/check-layer.md"]
```
