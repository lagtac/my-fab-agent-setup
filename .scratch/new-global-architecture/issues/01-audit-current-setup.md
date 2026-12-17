# Audit current agent setup

Type: research
Status: open
Blocked by:

## Question

What is the exact current state of the agent configuration before the new source architecture is designed?

Record:

- Installed OpenCode version and which configuration generation its keys belong to (`plugin`/`plugins`, `permission`/`permissions`, `bash`/`shell`, `task`/`subagent`).
- Global and project configuration files currently in use, including harness manifests (`src/_harnesses/*/links.json`, `links.json`) and linked paths.
- Contents and purpose of the active source under `src/` (rules, commands, agents, skills, profiles) and the preserved experiments `src/experiments/global2` and `src/experiments/global3` (`_AGENTS.md`, `rules-journal.md`, `rules-process.md`, `rule-failures.md`, `rule-review.md`).
- Installed skill collections, skill names, lock state (`skills-lock.json`), and any duplicate or conflicting skill names across collections.
- Plugins installed and pinned tags.
- Any instructions that conflict or duplicate each other across global layers and projects.

Output: a findings note linked from this ticket's answer; no configuration changes.
