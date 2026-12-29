# 02: Record artifact kind in install state

**What to build:** Every install state record written by a run carries the artifact kind it came from (`rules`, `agents`, `commands`, `skills`, or `assets`), so a later reconciled run can tell which kind owns each target. The state file keeps its existing shape: a records map keyed by target path, so records written by older fab versions remain readable.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] Each newly installed or updated target has a state record whose `kind` names its artifact kind.
- [ ] The state file still uses the existing records-map shape; legacy records without `kind` load without error.
- [ ] Full-kind reconciliation behavior is unchanged: stale legacy records are still eligible for removal and cleanup still respects scope and output roots.
- [ ] Reinstalling or updating a target that had a legacy kind-less record rewrites that record with its kind.
- [ ] Tests assert the state contract through the existing process-level CLI seam, and the project gate (`make check`) passes.
