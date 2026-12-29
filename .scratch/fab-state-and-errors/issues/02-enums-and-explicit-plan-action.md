# 02: Enums for fixed values and explicit plan action

**What to build:** Represent scope, artifact kind, install mode, and plan action as string enums whose values equal the current string literals, with the artifact-kind enum shared from the fab-file module through the manifest and install modules and the remaining enums kept in the install module. Give every plan item an explicit install-or-strip action: the empty-rules case becomes a strip action instead of absent content, and plan building, both reconciliation phases, and the empty-rules check and strip helpers branch on it. Serialization still writes plain strings. No observable behavior or state JSON shape changes.

**Blocked by:** 01 — Prefactor: clean up install planning and composition

**Status:** resolved

- [x] Scope, artifact kind, install mode, and plan action are string enums with values matching the current literals.
- [x] The artifact-kind enum lives beside the existing kind list and is shared with manifest and install code; no new module is added.
- [x] A plan item carries an explicit install-or-strip action; the sentinel of an absent content field no longer determines stripping.
- [x] Plan building, both reconciliation phases, and the empty-rules helpers branch on the explicit action.
- [x] State serialization and profile handling still use plain string values.
- [x] The existing CLI test suite passes unchanged.

## Comments

Resolved on integration branch `feat/fab-state-and-errors`. Scope, ArtifactKind, InstallMode, and PlanAction are string enums; plan items carry an explicit install-or-strip action; serialized values stay plain strings. `make check` passes.
