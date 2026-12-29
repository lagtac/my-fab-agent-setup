# 03: Typed install state with strict validation and state-read errors

**What to build:** Model install state as a typed state container keyed by target path with typed records (target path, scope, harness, mode, source path or none, fingerprint, region flag), with explicit mapping conversion owned by the model. Keep the on-disk JSON format byte-compatible: same keys, same sorted key order, paths as strings, null source for rules, region key written only when true. Loading rejects malformed state (non-object top level, missing or non-mapping records, missing required record fields, wrong field types, unknown keys at top level or in records) as a corrupt-state error with exit 2; legacy records without a region key load with region false. Only a missing state file returns empty state; any other read error becomes a `fab` error naming the path with exit 2. Add process-level tests for unknown top-level key, unknown record key, wrong field type, and unreadable state, asserting exit codes and that no target is mutated.

**Blocked by:** 02 — Enums for fixed values and explicit plan action

**Status:** resolved

- [x] Install state is modeled by typed containers and records, with serialization and parsing owned by the model.
- [x] Target paths are stored as paths and records are keyed by path, serialized back to strings.
- [x] State records use the scope and mode enums from ticket 02.
- [x] The serialized state JSON keeps its keys, ordering, and value shapes.
- [x] Legacy records missing the region key load with region false.
- [x] Malformed records, wrong field types, and unknown top-level or record keys fail as corrupt state with exit 2.
- [x] A missing state file returns empty state; other state read errors fail with a `fab` error naming the path and exit 2.
- [x] New process-level tests cover unknown top-level key, unknown record key, wrong field type, and unreadable state.
- [x] Failed validation leaves no target mutated.

## Comments

Resolved on integration branch `feat/fab-state-and-errors`. Install state uses typed `InstallState`/`StateRecord` models keyed by `Path` with strict validation, byte-compatible JSON, legacy region default, state-read error wrapping, and process-level tests. `make check` passes.
