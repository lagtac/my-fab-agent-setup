# 01: Prefactor: clean up install planning and composition

**What to build:** Remove the unused prefix plumbing from profile composition and the stale commented-out generated-marker constant. Replace the repeated source-existence checks in install planning with one helper used for rules, agents, commands, skills, and assets, preserving the existing "missing module" and "missing asset" messages and exit codes; rules rendering keeps its own read guard. No observable behavior changes.

**Blocked by:** None (can start immediately)

**Status:** resolved

- [x] Profile composition no longer threads an unused prefix parameter through its recursion.
- [x] The unused commented-out generated-marker constant is deleted.
- [x] Install planning validates rule, agent, command, skill, and asset sources through one helper.
- [x] Missing module and missing asset errors keep their current wording and exit codes.
- [x] Rules rendering still guards its own file read.
- [x] The existing CLI test suite passes unchanged.

## Comments

Resolved on integration branch `feat/fab-state-and-errors`. Unused composition prefix plumbing and commented marker constant removed; install planning source checks share one helper while preserving existing messages and exit codes (rules require a file). `make check` passes.
