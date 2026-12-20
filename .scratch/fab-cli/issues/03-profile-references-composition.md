# 03: Profile references and recursive composition

**What to build:** The composition engine: `profiles` references resolve recursively in order, referenced profiles compose first then the document's own lists append, artifacts dedupe per kind preserving first occurrence, cycles fail with the reference chain shown, empty lists clear inherited selections, and `.json` fab files load alongside TOML.

**Blocked by:** 02 — All artifact kinds, both harnesses, and link mode

**Status:** ready-for-agent

- [ ] `profiles` references resolve recursively; referenced profiles compose first in order, then the document's own lists append.
- [ ] A profile reached multiple times composes once; cycles fail with the reference chain shown.
- [ ] Resolved artifact sources dedupe per kind, preserving first occurrence.
- [ ] A list key present in a later layer replaces the earlier list (`rules = []` clears inherited rules).
- [ ] Referenced profiles inherit the resolved `modules_prefix` unless they override it in their own `[config]`.
- [ ] `.toml` and `.json` fab files load by suffix; both `fab.conf.toml` and `fab.conf.json` at one scope fail as ambiguous.
