# 01: Default harnesses from fab config

**What to build:** Operators can declare `[config] default_harnesses` in any fab config layer and run `fab install` without repeating `--harness`. When `--harness` is absent, the effective default harness list is used. An explicit `--harness` replaces the defaults entirely rather than appending to them. If neither supplies a harness, the run fails with an input error (exit 2).

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] `[config] default_harnesses` is accepted in TOML and JSON fab files as a list of strings; wrong types and non-string entries are rejected with an input error naming the file; unknown `[config]` keys remain rejected.
- [ ] Config layering follows the existing list merge rule: a later layer's list replaces an earlier one, an absent key inherits, and an empty list clears the inherited value.
- [ ] With no `--harness`, the effective `default_harnesses` supplies the harness list; an explicit `--harness` targets only the named harnesses and never appends to defaults; with neither present the run exits 2.
- [ ] An unknown harness name in `default_harnesses` fails with the existing unknown-harness error.
- [ ] The canonical global config keeps `default_harnesses = ["opencode"]` and is accepted; the repository's project fab file leaves the key unset and inherits it.
- [ ] Fab documentation describing config schema, concepts, getting started, architecture, and CLI usage explains `default_harnesses` and how explicit `--harness` replaces defaults; the glossary gains a short implementation-free entry for default harnesses.
- [ ] Tests cover all behaviors above through the existing process-level CLI seam, and the project gate (`make check`) passes.
