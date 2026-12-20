# 06: Repo data migration to the flat schema and fab manifests

**What to build:** The repo's own profile collection and config become consumable by fab.

**Blocked by:** 02 — All artifact kinds, both harnesses, and link mode; 03 — Profile references and recursive composition

**Status:** ready-for-agent

- [ ] `src/profiles/**` converted to the flat schema with current module paths (`rules/core/...` and the actual skill directory names).
- [ ] `src/config/fab.conf.json` replaced with a canonical `src/config/fab.conf.toml` pointing at `src/profiles/`.
- [ ] Harness `links.json` replaced with `fab.json` adapter manifests.
- [ ] `src/profiles/example-schema.toml` and the old Markdown profiles removed.
- [ ] Running `fab` against the real repo produces a correct install.
