# Editing rules and profiles

Change universal rules in `src/modules/rules/core/` and context rule modules in
`src/modules/rules/contexts/`. Profiles in `src/profiles/` are flat lists of
module paths relative to the modules prefix; edit a profile to add, remove, or
reorder modules. Authoring a project profile is the same thing: list the rule
modules you want under `rules`, then agents, commands, and skills under their
own keys. The default global profile lists `rules/core/identity.md` and every
universal rule module in order. The full profile schema is in `schema.md`.

After editing a module or profile, reinstall. For a global install, pin the
global config so a project `fab.toml` in the current directory does not layer
into it:

```sh
fab --config ~/.config/fab/fab.conf.toml --scope global --harness opencode install
```

For a project install, run `fab --harness opencode install` from that project's
directory.

The harness reloads the composed instruction file (`AGENTS.md` or `CLAUDE.md`)
in place. fab owns only the rules region of that file, so prose you add outside
the markers survives the next install. Verify nothing regressed by running the
unit tests and the skills audit (see `getting-started.md`).
