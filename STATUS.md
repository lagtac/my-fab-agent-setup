---
skill: my-status
---

# Status

Updated: 2026-12-30

## Present state

The source of my agent configuration; `fab` composes the module corpora into OpenCode and Claude Code layouts, and 152 of 153 tests pass (the canonical config's `default_harnesses` breaks one harness-error test). [Roadmap](ROADMAP.md) · [Changelog](CHANGELOG.md)

## Active

None.

## Blocked

- Decide permissions, threat model, and secrets hygiene — waits for [01](.scratch/new-global-architecture/issues/01-audit-current-setup.md), [02](.scratch/new-global-architecture/issues/02-platform-behaviour-checks.md) — [06](.scratch/new-global-architecture/issues/06-permission-matrix-secrets.md)
- Prototype the project template — waits for [06](.scratch/new-global-architecture/issues/06-permission-matrix-secrets.md) — [10](.scratch/new-global-architecture/issues/10-project-template-prototype.md)
- Run the first workflow and set thresholds — waits for [10](.scratch/new-global-architecture/issues/10-project-template-prototype.md) — [11](.scratch/new-global-architecture/issues/11-first-workflow-measurement.md)
- Validate portability on a second project — waits for [11](.scratch/new-global-architecture/issues/11-first-workflow-measurement.md) — [12](.scratch/new-global-architecture/issues/12-second-project-proof.md)

## Next

- Audit current agent setup — [01](.scratch/new-global-architecture/issues/01-audit-current-setup.md)
- Verify platform behaviour the architecture depends on — [02](.scratch/new-global-architecture/issues/02-platform-behaviour-checks.md)
- Audit existing project tracking conventions and skills — [03](.scratch/new-global-architecture/issues/03-tracking-conventions-audit.md)
