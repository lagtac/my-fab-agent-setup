# Decide the project tracking model

Type: grilling
Status: resolved
Blocked by: 03

## Question

How does a project track work under the new architecture, and how do workflow stages read and write it?

Settle:

- Ownership and roles: spec, tickets, status view, roadmap, worklog, changelog, glossary, ADRs. Keep ADR-0002 (roadmap indexes initiatives) and ADR-0003 (status rendered from tracker, never edited).
- Tracker kinds supported (local markdown, GitHub issues) and how a project declares its tracker in `AGENTS.md`.
- What the new source configuration under `src/` provides (instructions, skills, commands) versus what each project supplies (template files, paths).
- How each workflow stage records its output and gate in tracking.
- How wayfinder maps fit.
- Triage labels vocabulary.

Output: decision recorded, child spec for project tracking and memory, ADRs for any invariant-level choice.
