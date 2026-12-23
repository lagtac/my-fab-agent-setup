# Wayfinder map: New global architecture (`src/`)

## Destination

A new global configuration under `src/` plus project template, verification protocol, and project tracking — specified, decided, and built, validated on a second project. Parent spec: `docs/plans/new-global-architecture.md`.

## Notes

- Local-markdown tracker: tickets are files in `./issues/NN-<slug>.md`, `Type:` is `research`/`prototype`/`grilling`/`task`, `Status:` is `open`/`claimed`/`resolved`, blocking is a `Blocked by: NN, NN` line.
- Consult the parent spec at `docs/plans/new-global-architecture.md` for requirements, invariants, and the decision register.
- Consult `docs/adr/0001`–`0009` and `docs/agents/issue-tracker.md`, `docs/agents/triage-labels.md`.
- One ticket per session; claim before work. Refer to tickets by title, never bare number.
- Research tickets may run in parallel; each produces facts, not design.
- Grilling tickets are human in the loop; resolve with the `grilling` and `domain-modeling` skills.
- Target artifact is the source tree under `src/`, aligning with `src/AGENTS.md` and `docs/linking.md`.

## Decisions so far

<!-- none yet -->

## Not yet specified

- Concrete content and wording standard of the global ruleset (`src/instructions.md`, `src/rules/`, `src/profiles/`).
- File layout and naming under `src/profiles/`, and how profiles select modules.
- Whether the new default profile replaces the current default profile or coexists with it during migration, and which files survive.
- Reviewer agent definition and which review skill it uses.
- Exact project template contents: `opencode.json`, `AGENTS.md`, `scripts/verify.sh`, tracking files.
- Token, rework, and spend thresholds (set after three measured tasks).
- Choice of second project for portability validation.
- What CI drift checks cover and where they run.

## Out of scope

- External agent orchestration frameworks.
- Autonomous background development agents.
- Separate long-term agent memory engines.
- Automated self-improvement without a human-set threshold or a human-started run.
- Parallel implementer subagents.
- Complex multi-agent hierarchies.
- Two skills owning the same activity within one project.
- Automatic workflow selection.
- A fixed vendor for skills, platform, or model provider.
