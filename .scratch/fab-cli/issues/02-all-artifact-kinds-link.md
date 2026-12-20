# 02: All artifact kinds, both harnesses, and link mode

**What to build:** The harness adapter manifest drives every artifact kind (agents, commands, skills, assets) into per-kind layouts for both opencode and claude; `link` installs non-rule artifacts as symlinks while `copy` writes real files; selecting a kind a harness's layout omits fails the run naming the harness and kind.

**Blocked by:** 01 — `fab` package, CLI surface, harness adapter manifest, rules-only install

**Status:** ready-for-agent

- [ ] `fab.json` manifests drive `project` layouts for instructions, agents, commands, skills, and assets, for opencode and claude.
- [ ] Agents, commands, skills, and assets install unchanged, with file and skill directory names taken from source basenames and assets preserving paths below `assets_root`.
- [ ] `link` makes non-rule artifacts symlinks to resolved module sources; `copy` writes real files/directories.
- [ ] Selecting a kind a requested harness's layout omits fails the run naming the harness and kind.
- [ ] Only selected harnesses' `[assets]` entries are validated and installed; entries for other harnesses are ignored.
- [ ] Collisions between two different sources targeting the same destination abort with a report before writing.
