# 03: Kind-selection flags and partial reconciliation

**What to build:** The `install` command accepts boolean kind-selection flags `--rules`, `--agents`, `--commands`, `--skills`, `--assets`, and `--all`. A run synchronizes only the selected kinds: unselected kinds' installed files and state records are untouched, and their modules are not validated. Selected kinds are fully reconciled, including stale-target removal within those kinds only. With no kind flag, behavior matches `--all`.

**Blocked by:** 02 (Record artifact kind in install state)

**Status:** ready-for-agent

- [ ] Each specific flag selects its kind, and multiple specific flags combine as a union of selected kinds.
- [ ] `--all` combined with any specific kind flag is rejected as a usage error (exit 2); omitting all kind flags is equivalent to `--all`.
- [ ] Only selected kinds enter validation and plan construction; a broken or missing module in an unselected kind does not fail the run.
- [ ] Unselected kinds' installed files and state records are left completely untouched by a partial run.
- [ ] Stale targets of selected kinds are removed as usual, while stale targets of unselected kinds are not considered.
- [ ] Legacy state records without a kind are excluded from stale removal during partial selection; they remain eligible under a full selection (`--all` or no kind flags), and reinstalling a legacy target records its kind.
- [ ] Rules selection preserves existing region behavior, including replacing the region and stripping it when the resolved rules list is empty.
- [ ] Selected assets install only for the selected harnesses.
- [ ] No `--profiles` install kind is added.
- [ ] Fab documentation (schema, concepts, getting started, architecture, README) explains kind flags, partial reconciliation, legacy-state handling, and `--all`; the glossary gains a short implementation-free entry for kind selection.
- [ ] Tests cover all behaviors above through the existing process-level CLI seam, and the project gate (`make check`) passes.
