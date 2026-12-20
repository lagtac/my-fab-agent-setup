# 07: Remove obsolete tooling, regenerate docs, restore flake

**What to build:** Old tooling removed and the flake and living docs updated for the fab workflow.

**Blocked by:** 05 — Install state, reconciliation, and safety; 06 — Repo data migration to the flat schema and fab manifests

**Status:** ready-for-agent

- [ ] `scripts/build_config.py` and `scripts/link_config.py` and their tests removed; `scripts/skills_audit.py` and its tests kept.
- [ ] Committed `build/` outputs and the config-drift flake check removed.
- [ ] `flake.nix` exposes a `fab` package/app and checks for unit tests and the skills audit against `src/modules/skills`.
- [ ] `docs/linking.md`, `docs/rule-contexts.md`, `docs/editing-global-rules.md`, `AGENTS.md`, and `src/AGENTS.md` updated to the fab workflow.
- [ ] `nix flake check` passes.
