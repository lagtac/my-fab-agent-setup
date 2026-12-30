# The status view is rendered from the tracker, never edited

**Status:** Superseded by [ADR-0011](0011-project-memory-is-independent-of-the-tracker.md).

`STATUS.md` has one write path: a session updates the tracker, then rebuilds all four sections with no memory of the previous render. No one adds, moves, or removes a state line by hand, and no line survives unless the tracker justifies it. This includes a delegated session, a subagent, and a project prompt that says "move this ticket to Active".

We chose this after a wave implementation left the view wrong in both directions. It listed five merged tickets as "in progress on `ticket/…`", because each subagent was told to move its own ticket to `Active`. It omitted the five tickets of the next wave, because the parent ticket had split into nine children and nobody re-rendered. A hand edit is a second copy of tracker state, and it goes stale in silence.

**Considered options:** Keep hand edits for speed. Rejected: the copy is the drift, and a fast stale view costs more than a render. Add a periodic drift check that compares the two files. Rejected: a check still permits the copy to exist, and the cheapest repair is to remove the copy and render instead.
