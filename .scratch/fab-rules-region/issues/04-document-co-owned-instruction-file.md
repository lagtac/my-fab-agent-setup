# 04: Record the co-owned contract in the domain docs

**What to build:** The domain vocabulary records the co-owned instruction file.
The glossary gains a **rules region** term, distinguishing it from the
heading-delimited **section** that skills own. A new ADR records the co-ownership
contract. The living fab docs describe co-ownership instead of whole-file
generation.

**Blocked by:** 02 (Adopt an unmarked file, reject malformed regions), 03 (Remove the region when rules are empty)

**Status:** resolved

- [ ] The glossary defines "rules region" as the fab-owned, marker-delimited block inside the instruction file, with an avoid-list distinguishing it from "section".
- [ ] A new ADR records that the instruction file is co-owned: fab owns the marker region, skills own heading sections, the operator owns everything else.
- [ ] The living fab docs describe co-ownership instead of whole-file generation.
- [ ] The docs note that deleting the markers by hand re-appends the region, and that an empty rules list is the way to remove fab's rules.

## Comments

Resolved on integration branch `fab-rules-region`. `GLOSSARY.md` gains the **rules region** term (with an avoid-list distinguishing it from the skill-owned **section**); `docs/adr/0010-co-owned-instruction-file.md` records the co-ownership contract; `docs/fab/concepts.md`, `editing.md`, and `getting-started.md` describe co-ownership and note both the marker-deletion and `rules = []` behaviors.
