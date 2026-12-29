# 02: Record artifact kind in install state

**What to build:** Every install state record written by a run carries the artifact kind it came from (`rules`, `agents`, `commands`, `skills`, or `assets`), so a later reconciled run can tell which kind owns each target. The record model is the existing typed strict state model: `kind` is optional when parsing (legacy records lack it) and emitted when writing, using the existing artifact-kind vocabulary. The top-level state shape stays a records map keyed by target path. Older fab versions reject the new record key as corrupt state, so downgrading after new records are written is not supported; the new version still reads legacy records without `kind`.

**Blocked by:** None (can start immediately)

**Status:** resolved

- [x] Each newly installed or updated target has a state record whose `kind` names its artifact kind from the shared artifact-kind set.
- [x] The state file's top-level records-map shape is unchanged; legacy records without `kind` load without error as legacy/unknown kind.
- [x] A record with a present but invalid `kind` value fails strict state validation as corrupt state; unknown record keys other than `kind` remain rejected.
- [x] Full-kind reconciliation behavior is unchanged: stale legacy records are still eligible for removal and cleanup still respects scope and output roots.
- [x] Reinstalling or updating a target that had a legacy kind-less record rewrites that record with its kind.
- [x] The existing state key-shape test is updated to include the new `kind` field, and tests assert the state contract through the existing process-level CLI seam.
- [x] The project gate (`make check`) passes.

## Comments

Resolved on integration branch `feat/fab-default-harnesses-and-kinds`. State records include artifact `kind`; legacy records without it parse; invalid or unknown record fields fail as corrupt state; reinstalling a legacy target records its kind. `make check` passes.
