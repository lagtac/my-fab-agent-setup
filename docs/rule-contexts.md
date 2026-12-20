# Rule contexts

Context rules apply to one kind of project. They live under
`src/modules/rules/contexts/`, and each context profile under
`src/profiles/contexts/` selects its module. They do not load automatically; a
project opts in by referencing the context profile from its `fab.toml`.

Pick the file that matches the project:

- `src/profiles/contexts/coding.toml` — applications and services.
- `src/profiles/contexts/coding-light.toml` — small scripts and repo tooling.
- `src/profiles/contexts/research.toml` — research tasks.
- `src/profiles/contexts/writing.toml` — writing tasks.

## Applying a context

Context profiles select one context module and carry no `modules_prefix`, so
they are composed by reference: list them in the project's `fab.toml` under
`profiles`. The canonical global config supplies `modules_prefix` and selects
the default universal profile, so a project that wants only the context rules
replaces that selection with the context profile:

```toml
profiles = [
  "~/workspace/projects/my-fab-agent-setup/src/profiles/contexts/coding.toml",
]
```

To keep the default universal rules and add a context, list both:

```toml
profiles = [
  "~/workspace/projects/my-fab-agent-setup/src/profiles/global/default.toml",
  "~/workspace/projects/my-fab-agent-setup/src/profiles/contexts/coding.toml",
]
```

Then install from the project directory:

```sh
fab --harness opencode copy
```

`profiles` in a later layer replaces any earlier `profiles` list, so list every
profile you want when overriding. With no global config, the project's
`fab.toml` must also set `modules_prefix`:

```toml
[config]
modules_prefix = "~/workspace/projects/my-fab-agent-setup/src/modules"
```

## More than one context

A project that spans two kinds, such as a coding project with a docs site, can
list both context profiles in the same `profiles` array. The composed
instruction file (`AGENTS.md` for OpenCode, `CLAUDE.md` for Claude Code) then
carries both contexts in order.
