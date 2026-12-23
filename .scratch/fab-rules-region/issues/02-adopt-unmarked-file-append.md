# 02: Adopt an unmarked file, reject malformed regions

**What to build:** An existing instruction file with no region markers gets the
region appended at the end, without touching the existing prose. This replaces
the old "refuse unowned target" behavior for the instruction file only; other
artifact kinds keep their existing refusal. A file with a start marker but no
matching end marker, or markers out of order, fails as an input error naming the
target.

**Blocked by:** 01 (Rules region: compose and install)

**Status:** resolved

- [ ] Running fab against a hand-authored instruction file with no markers appends the region at the end and leaves the original prose intact.
- [ ] After the append, a rerun is idempotent and does not add a second region.
- [ ] The "refuse unowned target" guard still applies to non-rule artifacts (agents, commands, skills, assets).
- [ ] A file containing a start marker but no end marker, or markers out of order, fails with an input error (exit 2) naming the file and leaves the file unchanged.

## Comments

Resolved on integration branch `fab-rules-region`. An existing instruction file with no markers gets the region appended at the end (prose intact), including when a state record already exists (markers deleted by hand, or a legacy whole-file generated file). The "refuse unowned target" guard remains for non-rule artifacts. Malformed regions fail with exit 2 naming the file.
