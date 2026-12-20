# Decide migration from the current source tree to the new configuration

Type: grilling
Status: resolved
Blocked by: 01, 04, 05, 06, 07

## Question

How does the developer move from the current source tree (`src/` and `src/experiments/`) to the new configuration under `src/` without losing working setup?

Settle:

- Whether the new default profile replaces the current default or coexists during a transition.
- Which rules, commands, agents, skills, and failure logs are preserved, rewritten, or removed.
- Rollback path if a gate or permission misbehaves.
- The second project selected for portability validation and its expected setup steps.
- Acceptance evidence required before marking the parent spec Accepted.

Output: child spec for rollout and migration, with an ordered checklist.
