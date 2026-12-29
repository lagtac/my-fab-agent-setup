# 04: Wrap target and source read failures

**What to build:** Wrap unreadable or non-UTF-8 target and source reads so no raw traceback escapes the CLI. Reads during validation and fingerprinting (region fingerprinting, overwrite and removal checks, empty-rules validation, path digesting) fail with a `fab` error naming the path and exit 2. Read or decode failures during mutation (region install, region strip, and the install action) fail with a `fab` error exposing the mutation context and exit 1, matching the documented write-conflict category. Existing error messages and exit codes for missing modules, collisions, modified targets, and unowned targets stay unchanged. Add a process-level test for a non-UTF-8 instruction target asserting the exit code, path in stderr, and no mutation.

**Blocked by:** 03 — Typed install state with strict validation and state-read errors

**Status:** resolved

- [x] Unreadable or non-UTF-8 targets and sources during validation or fingerprinting raise a `fab` error with path context and exit 2.
- [x] Read or decode failures while installing rules or stripping the region raise a `fab` error with exit 1.
- [x] Existing exit codes and messages for missing modules, collisions, modified targets, and unowned targets are unchanged.
- [x] A non-UTF-8 instruction target fails cleanly with exit 2 and the path in stderr, leaving the file untouched.
- [x] The full CLI test suite passes.

## Comments

Resolved on integration branch `feat/fab-state-and-errors`. Validation/fingerprinting reads wrap as exit 2 `fab` errors naming the path; mutation reads/writes wrap as exit 1 write-phase errors; process-level tests cover non-UTF-8 targets and read failures. `make check` passes.
