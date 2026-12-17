# Decide permissions, threat model, and secrets hygiene

Type: grilling
Status: open
Blocked by: 01, 02

## Question

Which permission rules and secrets protections does the new source configuration under `src/` set globally, and which does each project set?

Settle:

- Hard denies (`git push *`, `git merge *`, global skill deny) and why `deny` not `ask` where auto-approval exists.
- Per-agent rules for Plan, Explore, Build, Reviewer.
- Project-level allowlists and documentation-only edit paths, including rule ordering (last match wins).
- Secrets hygiene: `.env`, credential files, MCP config, network, installs.
- Behavior when a platform version cannot enforce a rule (fallback).
- What is checked by verification or CI.

Output: child spec for platform configuration and permissions, permission rule contract, and any needed ADR.
