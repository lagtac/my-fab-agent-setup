---
skill: my-worklog
---

# Worklog

## 2026-12-30

- 2026-12-28: Added the CI check workflow, the default-harnesses and kind-selection spec and tickets, the chat agent, project-memory skill install, and `default_harnesses` config; clarified global config layering and refreshed `STATUS.md`.
- 2026-12-29: Moved engineering rules into context modules, refined the engineering and coding rules, moved coding rules into the `my-coding` skill, trimmed the writing context, installed and locked `asd-ste100`, and scoped check tools to project code.
- Hardened `fab` install state and error handling (typed records, enums, wrapped read failures) and resolved `.scratch/fab-state-and-errors/`.
- Added multi-harness global scope, artifact-kind state records, `default_harnesses`, kind-selection flags, partial reconciliation, and docs/glossary updates, resolving `.scratch/fab-default-harnesses-and-kinds/`; enforced ruff annotations and updated canonical rules and config.
- Updated project memory: marked `fab-cli` 01–07 and `rules-eval` 01–04 resolved in the tracker, re-rendered `STATUS.md`, and created `ROADMAP.md`, `CHANGELOG.md`, and `WORKLOG.md`.
- Decision: marked tracker tickets resolved only where implementation or resolution comments were already on `main`, so the status view renders from real tracker state.
- Handoff: the unblocked frontier is the new-global-architecture audits `01-audit-current-setup`, `02-platform-behaviour-checks`, and `03-tracking-conventions-audit` under `.scratch/new-global-architecture/issues/`.
- Decoupled project memory from the issue tracker: added proposed [ADR-0011](docs/adr/0011-project-memory-is-independent-of-the-tracker.md), marked ADR-0002 partly superseded and ADR-0003 superseded, rewrote `my-status` to own and edit `STATUS.md` directly, and removed tracker resolution from the roadmap, changelog, and setup skills, the routing rule, `AGENTS.md`, `GLOSSARY.md`, and `docs/skills/project-memory-skills.md`.
- Fixed the lifecycle reference in the four project-memory skills to `../my-setup-project-memory/lifecycle.md` in both the canonical modules and the installed copies.
- Decision: project memory and the issue tracker have separate ownership; `my-status` updates `STATUS.md` directly rather than rendering tracker state, so neither system silently goes stale from the other.
- Handoff: accept or revise proposed [ADR-0011](docs/adr/0011-project-memory-is-independent-of-the-tracker.md); `make test` currently fails `test_canonical_and_repo_configs_are_valid_without_default_harnesses` because `src/config/fab.conf.toml` now sets `default_harnesses`.
