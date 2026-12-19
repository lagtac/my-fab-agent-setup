---
description: reviews global rule violations and proposes a fix.
---

# rule review prompt

harness_config=~/.config/opencode

Read `$harness_config/AGENTS.md` and `$harness_config/rule-failures.md`.

Sort each log entry into one kind:
A. A rule existed and you ignored it.
B. No rule covered it.
C. A one-off with no pattern.

For A, shorten the rule or propose a check that enforces it.
For B, propose at most one rule. Say if it belongs in a project file instead.
For C, change nothing.

The total rule count must not rise. For each rule you add, delete or merge one.

Output a diff of `AGENTS.md`. Do not apply it.
