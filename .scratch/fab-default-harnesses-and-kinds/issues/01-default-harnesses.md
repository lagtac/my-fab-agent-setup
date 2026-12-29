# 01: Default harnesses from fab config

**What to build:** Operators can declare `[config] default_harnesses` in any fab config layer and run `fab install` without repeating `--harness`. The key is optional: leaving it unset is valid config, and `--harness` must then name at least one harness. When `--harness` is absent, the effective default harness list is used. An explicit `--harness` replaces the defaults entirely rather than appending to them. If neither `default_harnesses` nor `--harness` supplies a harness, the run fails with an input error (exit 2).

**Blocked by:** None (can start immediately)

**Status:** resolved

- [x] `[config] default_harnesses` is accepted when present in TOML and JSON fab files as a list of strings; the key may be omitted and an omitted key is valid config; wrong types and non-string entries are rejected with an input error naming the file; unknown `[config]` keys remain rejected.
- [x] Config layering follows the existing list merge rule: a later layer's list replaces an earlier one, an absent key inherits, and an empty list clears the inherited value; when no layer supplies the key the effective value stays unset.
- [x] A fab file with no `default_harnesses` runs successfully when `--harness` is supplied; with no `default_harnesses` and no `--harness`, the run exits 2 with an input error.
- [x] With no `--harness`, the effective `default_harnesses` supplies the harness list; an explicit `--harness` targets only the named harnesses and never appends to defaults.
- [x] An unknown harness name in `default_harnesses` fails with the existing unknown-harness error.
- [x] The canonical global config leaves `default_harnesses` commented out and unset and remains valid config; the repository's project fab file also leaves the key unset.
- [x] Fab documentation (schema, concepts, getting started, architecture, README/CLI usage) explains `default_harnesses`, states clearly that the key is optional and missing is valid config, explains that explicit `--harness` replaces defaults, and states that a run fails only when neither `default_harnesses` nor `--harness` selects a harness; the glossary gains a short implementation-free entry for default harnesses.
- [x] Tests cover all behaviors above through the existing process-level CLI seam, and the project gate (`make check`) passes.

## Comments

Resolved on integration branch `feat/fab-default-harnesses-and-kinds`. `[config] default_harnesses` is optional, layered, and validated; explicit `--harness` replaces defaults; missing both fails with exit 2; docs and glossary updated. `make check` passes.
