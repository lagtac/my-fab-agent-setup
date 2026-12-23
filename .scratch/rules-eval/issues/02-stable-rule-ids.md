# 02: Stable rule ids across the corpus

**What to build:** Every rule in the corpus becomes addressable by a stable id, in the same syntax the bench parses, so any rule can be toggled by the bench and named in the journal. The engineering rules keep their existing ids; the other modules gain ids without rewording their content.

**Blocked by:** 01 (Rule bench — toggle and verdict)

**Status:** ready-for-agent

- [x] Each rule module exposes a stable id per rule, in the bench's parse format.
- [x] Existing engineering-rule ids are unchanged; other modules gain ids with no content rewording.
- [x] The bench resolves any id in the corpus to exactly one rule.

## Comments

Resolved on integration branch `rules-eval`: `feat(rules)` (`11785eb`). 125 ids added (`R11`–`R135`) across the 13 rule modules; engineering `R1`–`R10` unchanged; reference docs (`rules-journal.md`, `engineering-rules-process.md`) untouched.
