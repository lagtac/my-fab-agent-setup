---
skill: my-changelog-management
---

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- `fab`, a stdlib-only CLI that composes selected rules, agents, commands, skills, and harness assets from a fab file and installs them into OpenCode and Claude Code layouts, with config layering, recursive profiles, copy or symlink installs, install-state reconciliation, stale cleanup, and `--force` overrides. See [the fab spec](.scratch/fab-cli/spec.md).
- `[config] default_harnesses`, kind-selection flags (`--rules`, `--agents`, `--commands`, `--skills`, `--assets`, `--all`) with partial reconciliation, install-state records that carry artifact kind, and multi-harness global scope. See [the spec](.scratch/fab-default-harnesses-and-kinds/spec.md).
- Co-owned instruction files: `fab` writes its rules into a marker-delimited rules region, preserves hand-authored prose outside it, adopts unmarked files by appending, and removes only the region when rules are empty. See [the spec](.scratch/fab-rules-region/spec.md).
- `python3 -m rulebench` for single-rule toggle and reword variants and keep-or-drop verdicts, plus stable `R` ids across the rule corpus. See [the spec](.scratch/rules-eval/spec.md).
- Project-memory skills (`my-status`, `my-worklog`, `my-roadmap`, `my-changelog`) with shared lifecycle conventions and one-time `my-setup-project-memory` setup. See [the spec](.scratch/project-status-skills/spec.md).
- New agent skills and commands including `my-deep-research`, `my-tutor`, `my-arch-diagrams`, `my-dev-env`, `my-coding`, the read-only `chat` agent, `/implement`, and the Claude Code superpowers-wrapper plugin.
- Makefile check layer (`make setup`, `format`, `lint`, `typecheck`, `test`, `check`), CI workflow running it, `uv`-managed Python tooling, and Nix packages and apps for `fab` and the skills audit.
- `scripts/rules_audit.py`, which reports the last rule ID, the distinct rule count, and duplicate rule definitions across rule modules and skills, and exits non-zero on duplicates.
- The `/commit` command in the global config.

### Changed

- The `/commit` and `/push` commands now cover the Conventional Commits fallback, branch checks on `main`, preserving unrelated changes, expecting pre-push hook checks, and reporting pushed commits.
- Project-memory skills are independent of the issue tracker: `my-status` owns and updates `STATUS.md` directly, and the roadmap, worklog, and changelog skills no longer resolve or read tracker state. See [ADR-0011](docs/adr/0011-project-memory-is-independent-of-the-tracker.md).
- **BREAKING** `fab` uses a single `install` command; `--link` selects symlink mode for non-rule artifacts instead of a separate `link` subcommand.
- `fab` global scope installs multiple harnesses into their own global roots in one run; `--output` remains valid there only with one harness.
- **BREAKING** install-state records now include `kind`; older `fab` versions reject state written with the new field. Legacy records without `kind` still load. See [the spec](.scratch/fab-default-harnesses-and-kinds/spec.md).
- Composed rules no longer include the generated-file comment inside the rules region.
- The rule corpus is split into core, context, language, and tooling modules; coding rules moved to the `my-coding` skill. See [the rules spec](.scratch/rules-eval/spec.md).
- The `my-dev-env` skill ships its Python and TypeScript scaffolds inside the skill, with repo-local pre-commit and pre-push hooks and hook-install guidance that works without a global `core.hooksPath` dispatcher.
- The canonical global config and profiles moved to the flat fab schema under `src/`, with harness adapter manifests.

### Fixed

- Project-memory skills now reference `../my-setup-project-memory/lifecycle.md` for the shared lifecycle rules.
- `fab` rejects corrupt or unreadable install state and unreadable or non-UTF-8 instruction files with a `fab` error naming the path and the documented exit code, instead of a traceback or silently treating unreadable state as empty. See [the spec](.scratch/fab-state-and-errors/spec.md).
- Unmarked instruction files with an existing install record are adopted by appending the rules region; malformed or nested region markers fail as input errors.
- Repaired helper-script and plugin paths after repository reorganizations.

### Removed

- The old `scripts/build_config.py` and `scripts/link_config.py` workflow, committed `build/` outputs, and Markdown profiles, replaced by `fab`. See [the fab spec](.scratch/fab-cli/spec.md).
- The `my-todo`, `my-dev-reports`, and `my-briefing` skills.

### Docs

- Added the `docs/fab/` guide (getting started, concepts, schema, contexts, editing, architecture), the `GLOSSARY.md` vocabulary for fab and project memory, the project-memory skills guide, and project-memory ADRs.
