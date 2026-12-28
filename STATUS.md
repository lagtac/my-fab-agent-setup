---
skill: my-status
---

# Status

Updated: 2026-12-23

## Present state

The source of my agent configuration; `fab` composes the module corpora into
OpenCode and Claude Code layouts, and the suite passes with 102 tests.

## Active

None.

## Blocked

- All artifact kinds, both harnesses, and link mode — waits for [01](.scratch/fab-cli/issues/01-fab-cli-rules-install.md) — [02](.scratch/fab-cli/issues/02-all-artifact-kinds-link.md)
- Profile references and recursive composition — waits for [02](.scratch/fab-cli/issues/02-all-artifact-kinds-link.md) — [03](.scratch/fab-cli/issues/03-profile-references-composition.md)
- Project vs global scope, output, global roots, single/multi harness — waits for [02](.scratch/fab-cli/issues/02-all-artifact-kinds-link.md) — [04](.scratch/fab-cli/issues/04-scope-output-global-roots.md)
- Install state, reconciliation, and safety — waits for [03](.scratch/fab-cli/issues/03-profile-references-composition.md), [04](.scratch/fab-cli/issues/04-scope-output-global-roots.md) — [05](.scratch/fab-cli/issues/05-install-state-reconciliation.md)
- Repo data migration to the flat schema and fab manifests — waits for [02](.scratch/fab-cli/issues/02-all-artifact-kinds-link.md), [03](.scratch/fab-cli/issues/03-profile-references-composition.md) — [06](.scratch/fab-cli/issues/06-repo-data-migration.md)
- Remove obsolete tooling, regenerate docs, restore flake — waits for [05](.scratch/fab-cli/issues/05-install-state-reconciliation.md), [06](.scratch/fab-cli/issues/06-repo-data-migration.md) — [07](.scratch/fab-cli/issues/07-remove-tooling-docs-flake.md)
- Decide permissions, threat model, and secrets hygiene — waits for [01](.scratch/new-global-architecture/issues/01-audit-current-setup.md), [02](.scratch/new-global-architecture/issues/02-platform-behaviour-checks.md) — [06](.scratch/new-global-architecture/issues/06-permission-matrix-secrets.md)
- Prototype the project template — waits for [06](.scratch/new-global-architecture/issues/06-permission-matrix-secrets.md) — [10](.scratch/new-global-architecture/issues/10-project-template-prototype.md)
- Run the first workflow and set thresholds — waits for [10](.scratch/new-global-architecture/issues/10-project-template-prototype.md) — [11](.scratch/new-global-architecture/issues/11-first-workflow-measurement.md)
- Validate portability on a second project — waits for [11](.scratch/new-global-architecture/issues/11-first-workflow-measurement.md) — [12](.scratch/new-global-architecture/issues/12-second-project-proof.md)
- Stable rule ids across the corpus — waits for [01](.scratch/rules-eval/issues/01-rule-bench.md) — [02](.scratch/rules-eval/issues/02-stable-rule-ids.md)

## Next

- `fab` package, CLI surface, harness adapter manifest, rules-only install — [01](.scratch/fab-cli/issues/01-fab-cli-rules-install.md)
- Audit current agent setup — [01](.scratch/new-global-architecture/issues/01-audit-current-setup.md)
- Verify platform behaviour the architecture depends on — [02](.scratch/new-global-architecture/issues/02-platform-behaviour-checks.md)
- Audit existing project tracking conventions and skills — [03](.scratch/new-global-architecture/issues/03-tracking-conventions-audit.md)
- Rule bench — toggle and verdict — [01](.scratch/rules-eval/issues/01-rule-bench.md)
- Glossary terms — [03](.scratch/rules-eval/issues/03-glossary-terms.md)
- Reconcile the self-improvement scope — [04](.scratch/rules-eval/issues/04-reconcile-scope.md)
