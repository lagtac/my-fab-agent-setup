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

## 2026-12-31

- 2026-12-30: Added `scripts/rules_audit.py` and process-level tests to report the last rule ID, distinct rule count, and duplicate rule definitions across rule modules and skills; kept definition-only matching and duplicate file/line locations while compressing extraction to a generator.
- 2026-12-30: Fixed test harness environment leakage so the full suite passes (159 tests), and added the `/commit` command to the global config with updated commit and push guidance for branch checks, preserving unrelated changes, pre-push hooks, and push reporting.
- Decision: the rules audit scans all of `src/modules` and counts only directive definitions, because rules moved into skills retain their IDs and prose references should not count as rules.
- Refreshed project memory: updated `STATUS.md` with the passing test count and recorded the rules audit and command guidance in `CHANGELOG.md`.
- Handoff: the unblocked frontier remains the new-global-architecture audits `01-audit-current-setup`, `02-platform-behaviour-checks`, and `03-tracking-conventions-audit` under `.scratch/new-global-architecture/issues/`.

## 2027-01-02

- 2027-01-02: Moved the `my-dev-env` Python and TypeScript scaffolds into the skill under `scaffolds/`, added repo-local `.githooks/pre-commit` and `.githooks/pre-push` to each scaffold, and rewrote the hook guidance to resolve an effective `core.hooksPath` or fall back to a repo-local one set by `make setup` (0b2c8a7).
- Decision: scaffolds ship inside `my-dev-env` and hooks stay repo-local, so a project works in any location without a global `core.hooksPath` dispatcher.
- Enabled `default_harnesses = ["opencode"]` and added `commands/push.md` to the canonical global config, and updated the canonical config test to expect the default harness.
- Handoff: run the global `fab` install for the config change; the `my-dev-env` scaffolds need no follow-up.
