# 03: Kind-selection flags and partial reconciliation

**What to build:** The `install` command accepts boolean kind-selection flags `--rules`, `--agents`, `--commands`, `--skills`, `--assets`, and `--all`. A run synchronizes only the selected kinds: unselected kinds' installed files and state records are untouched, and their modules are not validated. Selected kinds are fully reconciled, including stale-target removal within those kinds only. With no kind flag, behavior matches `--all`.

**Blocked by:** 02 (Record artifact kind in install state)

**Status:** resolved

- [x] Each specific flag selects its kind, and multiple specific flags combine as a union of selected kinds.
- [x] `--all` combined with any specific kind flag is rejected as a usage error (exit 2); omitting all kind flags is equivalent to `--all`.
- [x] Only selected kinds enter validation and plan construction; a broken or missing module in an unselected kind does not fail the run.
- [x] Unselected kinds' installed files and state records are left completely untouched by a partial run.
- [x] Stale targets of selected kinds are removed as usual, while stale targets of unselected kinds are not considered.
- [x] Legacy state records without a kind are excluded from stale removal during partial selection; they remain eligible under a full selection (`--all` or no kind flags), and reinstalling a legacy target records its kind.
- [x] Rules selection preserves existing region behavior, including replacing the region and stripping it when the resolved rules list is empty.
- [x] Selected assets install only for the selected harnesses.
- [x] No `--profiles` install kind is added.
- [x] Fab documentation (schema, concepts, getting started, architecture, README) explains kind flags, partial reconciliation, legacy-state handling, and `--all`; the glossary gains a short implementation-free entry for kind selection.
- [x] Tests cover all behaviors above through the existing process-level CLI seam, and the project gate (`make check`) passes.

## Comments

Resolved on integration branch `feat/fab-default-harnesses-and-kinds`. Added kind-selection flags with union/`--all` semantics and partial reconciliation that leaves unselected kinds untouched, handles legacy records, preserves rules region behavior, and scopes assets to selected harnesses. Docs and glossary updated. `make check` passes.
