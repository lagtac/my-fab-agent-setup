# Project memory files are independent of the issue tracker

**Status:** Proposed.

The four project-memory skills own four files and nothing else. `my-status` owns and updates `STATUS.md` directly; it neither reads nor modifies tracker specs, tickets, or labels. Tracker operations belong to the tracker skills. The roadmap, worklog, and changelog may link to a spec or tracker item, but none of them derives state from the tracker.

We chose this because `STATUS.md` as a tracker render coupled two ownership domains. A tracker label could be mistaken for an execution state, and a stale tracker field would silently become stale project memory. Separate ownership keeps tracker mechanics with the tracker skills and the status record with `my-status`.

This supersedes [ADR-0003](0003-status-view-is-rendered-not-edited.md) and the status-view parts of [ADR-0002](0002-roadmap-indexes-tracker-owns-tickets.md).

**Considered options:** Keep `STATUS.md` as a rendered view over tracker state. Rejected: the tracker skills own issue state, so project memory must not read or write tracker files or assume their vocabulary. Reconcile `STATUS.md` against the tracker. Rejected: that still couples the two systems and makes one stale when the other changes.
