# fab CLI

`fab` composes a selection of agent artifacts — rules, agents, commands,
skills, and harness assets — from fab files into the layouts OpenCode and
Claude Code expect, in one command. It merges config layers, resolves profile
references, and installs (copy by default, `--link` for non-rule artifacts) into
the chosen harnesses, reconciling against recorded install state.

Read in order:

1. **Getting started** — set up `fab` on a fresh machine and do a first install.
2. **Concepts** — config and profiles, install modes, and reconciliation.
3. **Fab file schema** — the full reference for authoring fab files (profiles and configs), rules first.
4. **Rule contexts** — the context profiles and how to apply them.
5. **Editing rules and profiles** — how to change rule modules and profiles.
6. **Architecture** — how `src/fab/` is structured and how it composes and installs.

The vocabulary (`fab file`, `profile`, `config`, `composition`, `module`,
`artifact`, `harness`, `harness adapter`) is defined in `../../GLOSSARY.md`.
