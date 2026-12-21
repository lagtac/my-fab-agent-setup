# Source tree

This directory holds the source for the shared agent configuration:

- `fab/`: the composition/install CLI, installable via `pipx install .` and
  runnable as `fab`.
- `modules/`: the canonical corpora — `rules/` (core, contexts, engineering,
  languages), `agents/`, `commands/`, and `skills/`, plus `_harnesses/<harness>/`
  for each harness's config, `fab.json` manifest, and plugins.
- `../profiles/`: flat fab profiles (`global/`, `contexts/`) that select modules.
- `../config/fab.conf.toml`: the canonical global config.
