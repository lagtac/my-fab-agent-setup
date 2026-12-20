# Decide the global ruleset for the new source configuration

Type: grilling
Status: resolved
Blocked by: 01, 03

## Question

What belongs in the new global ruleset (`src/instructions.md` and `src/rules/`), and what belongs in project instructions, skills, or permissions instead?

Settle:

- Which rules are core, which are selectable modules, and which belong to profiles.
- The boundary: global rule vs project `AGENTS.md` vs skill vs platform permission.
- The wording standard for rules (concise, falsifiable, no duplication of skills).
- Conflict and precedence handling when global and project rules differ.
- The rule-failure feedback loop (`rule-failures.md`, `rule-review`) and whether it moves into the new source configuration.
- Context budget: how much global rule text loads in every session.
- What existing rules from the active source and preserved experiments carry over unchanged, get rewritten, or are dropped.

Output: decision recorded, child spec for the global ruleset, and an ADR if the decision is architectural.
