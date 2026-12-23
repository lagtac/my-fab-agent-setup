# Spec: New Global Architecture (`src/`)

**Status:** Proposed. Validation in the first workflow phase moves it to Accepted.
**Date:** 2026-12-16
**Owner:** Dimitris Chrysomallis
**Supersedes:** `docs/drafts/Agentic Development Environment.md` as the working spec. That draft remains the source of the initial invariants and phase notes.
**Destination artifact:** the new global configuration under `src/`, plus a reusable project template, a verification protocol, and project tracking, validated on a second project.

## 1. Purpose and scope

This parent spec defines how one developer works with coding agents in the terminal. The goal is a reliable, maintainable, low-cost workflow that does not lock the developer to a single platform, model provider, or skill vendor.

The starting configuration is OpenCode as the platform, DeepSeek as the default model provider, and a mix of Pocock and Superpowers skills. None is an architectural commitment; each is a reversible default whose value lives in configuration.

This document is an index and contract. It states the requirements, the invariants, the decision register, and the success criteria. Detailed designs live in child specs. Decisions that survive a platform or vendor swap live in ADRs. Work to resolve open questions and build the result lives as wayfinder tickets.

**Monthly budget:** about $10 to $20 for agentic tools, excluding the Lovable subscription. An estimate.

## 2. Architectural invariants

These are the only decisions that warrant ADR-style treatment. Each has a draft ADR.

| # | Invariant | ADR |
|---|---|---|
| I1 | The developer starts each stage. The model does not choose the process or advance the workflow on its own. | [ADR-0004](../adr/0004-developer-starts-each-stage.md) |
| I2 | The platform enforces the gates. A rule that exists only in a prompt is a request, not a control. Push bans, merge bans, and skill access are enforced by platform permissions and scripts. | [ADR-0005](../adr/0005-platform-enforces-gates.md) |
| I3 | The reviewer is independent of the implementer, running on a different model provider so the two do not share the same errors. | [ADR-0006](../adr/0006-independent-reviewer-provider.md) |

Everything else in this architecture is a default or a configuration value.

## 3. Reversible defaults

| Choice | Where the value is set | Swap cost | ADR |
|---|---|---|---|
| Platform | Agent, command, and permission files; platform adapter layer | Rewrites the adapter files only | ADR-0009 |
| Model provider | The `model` field of each agent | One edit per agent | ADR-0009 |
| Skill collection | Each project's skills folder and project skill permissions | Copy skills and edit the allowlist | ADR-0009 |

Workflow stages are defined in platform-neutral terms in the workflow-stages child spec. A platform change rewrites only the files that implement those stages.

Configuration decisions that shape the directory itself:

| Decision | ADR |
|---|---|
| Configure OpenCode's built-in agents; add only the reviewer. | [ADR-0007](../adr/0007-configure-built-in-agents.md) |
| Skills are project-owned; the global layer denies every skill by default. | [ADR-0008](../adr/0008-skills-are-project-owned.md) |

## 4. Requirements

- R1 Terminal-first use.
- R2 A default model provider, swappable without rewriting the workflow.
- R3 Specialized subagents for bounded tasks.
- R4 Explicit, predictable workflows with developer-started stages.
- R5 Reusable skills that follow the Agent Skills standard.
- R6 Low configuration and maintenance effort.
- R7 One methodology across projects; each project chooses its own skill mix.
- R8 Progressive, maintainable context rather than wrappers around existing skills.
- R9 An excellent global ruleset with a clear boundary between global rules, project rules, skills, and permissions.
- R10 Project tracking that is agent-readable and never drifts from its source of truth.
- R11 Everything pinned: platform, plugins, and skill collections.
- R12 Every completion report backed by real command output, including `scripts/verify.sh` exit codes.

## 5. Subsystem map

Each row names a child spec to be authored under `.scratch/<feature>/spec.md` once its decision tickets resolve, per the wayfinder map. The parent spec owns the invariants, requirements, success criteria, and decision register; child specs own their designs.

| # | Child spec | Scope | Feeds `src/` | Status |
|---|---|---|---|---|
| S1 | Global ruleset *(new)* | What belongs in global `_AGENTS.md` and `rules/` versus project `AGENTS.md`; wording standard; rule precedence; rule vs permission vs skill; rule-failure feedback loop (`rule-failures.md`, `rule-review`); context budget. | `src/instructions.md`, `src/rules/`, `src/profiles/`, `src/commands/rule-review.md` | Fog; blocked on ticket 01, 04 |
| S2 | Platform configuration and permissions | OpenCode version matrix, config keys, merge and precedence rules, shell/edit/skill rules, secrets hygiene, auto-approval caveats. | `src/_harnesses/` config files and harness mapping | Fog; blocked on ticket 02, 06 |
| S3 | Agents | Built-in agent roles, reviewer subagent, delegation rule, per-agent model pinning, model/provider swap. | Agent definitions, reviewer config | Drafted in source draft §5; needs verification |
| S4 | Skills | Per-project skill sets, stage vs helper skills, hiding mechanism, naming uniqueness, locks (`skills-lock.json`), discovery locations. | Global skill-deny rule; project allowlist template | Drafted in source draft §6; needs verification |
| S5 | Workflow stages | Feature, bugfix, and refactor stages, gates, stage outputs, small-change shortcut, no stage commands by default. | Stage skill contracts, `AGENTS.md` stage list | Drafted in source draft §7; needs verification |
| S6 | Verification protocol | `scripts/verify.sh` contract, output and exit-code reporting, review evidence, resolving findings, definition of done. | Verification skill/command, project template script | Drafted in source draft §8; needs verification |
| S7 | Project tracking and memory *(new)* | Tracker ownership; roles of spec, tickets, status, roadmap, worklog, changelog, glossary, ADRs; link-never-duplicate; rendered status (ADR-0003); triage labels; wayfinder maps; how each stage reads and writes tracking. | Project template tracking files; global tracking skills/instructions | Fog; blocked on ticket 03, 05 |
| S8 | Cost, feedback, and observability | Token and rework measurement, thresholds, monthly spend check, retrospective skill, session usage review. | Retrospective skill; measurement notes | Drafted in source draft §9; needs measurement |
| S9 | Harness adapters and config delivery *(new)* | Composed outputs from `scripts/build_config.py`, linking via `scripts/link_config.py`, generated skills audit, CI drift checks, fresh-machine bootstrap, harness capability parity. | `src/profiles/`, `src/_harnesses/`, committed `build/` outputs; drift check | Fog; blocked on ticket 07 |
| S10 | Rollout and migration *(new)* | Cutover from `global1`–`global3` to `global4`, what gets replaced or deleted, rollback, validation on a second project. | Migration steps; second-project proof | Fog; blocked on ticket 08 |

## 6. Decision register

The current draft mixes decisions with facts. These are the artifact classes and their current state:

- **Ratified invariants:** I1–I3, ADR drafts 0004–0006.
- **Drafted defaults:** ADR drafts 0007–0009. Promote to Accepted after the relevant research ticket confirms platform behaviour.
- **Open decisions (wayfinder grilling tickets):** global ruleset content (ticket 04), project tracking model (ticket 05), permission matrix and secrets hygiene (ticket 06), config delivery and adapter boundary (ticket 07), migration and coexistence with `global1`–`global3` (ticket 08).
- **Blocked-on-facts decisions (wayfinder research tickets):** platform behaviour checks (ticket 02), current configuration audit (ticket 01), existing tracking conventions audit (ticket 03).
- **Existing ADRs that constrain this effort:** ADR-0001, ADR-0002, ADR-0003 (project tracking vocabulary and rendered status).

The full open/blocked graph lives in the wayfinder map: `.scratch/new-global-architecture/map.md`.

## 7. Success criteria

1. No stage skill loads unless the developer starts it. Helper skills load only when an allowed stage skill invokes them.
2. No push or merge happens without the developer; the permission rules deny both hard.
3. Each stage ends before the next starts; the developer starts the next stage by loading its skill.
4. Every completion report shows the actual exit code of `scripts/verify.sh`.
5. Review runs on a different provider than implementation.
6. Every completion report is backed by real output; no check is claimed without running it.
7. Tokens per task, rework per task, and monthly spend stay within thresholds set after measuring three real tasks.
8. A second project needs only its own project configuration, `AGENTS.md`, `scripts/verify.sh`, and its chosen skill collection; no global configuration change is needed.
9. Changing the model provider requires only changes to model configuration.
10. Changing the platform requires rewriting only the platform adapter files; stage definitions and project workflow context remain.
11. The default model provider remains DeepSeek as long as its measured rework stays within threshold.
12. All global configuration is delivered through `src/` and the harness link manifests, with drift checks passing in CI.
13. A fresh machine reaches the same working setup by following the onboarding steps and running the build, link, and audit checks.

## 8. Out of scope

The initial implementation excludes, and each item returns only when a concrete requirement appears:

- External agent orchestration frameworks.
- Autonomous background development agents.
- Separate long-term agent memory engines.
- Automated self-improvement without a human-set threshold or a human-started run.
- Parallel implementer subagents.
- Complex multi-agent hierarchies.
- Two skills that own the same activity within one project.
- Automatic workflow selection.
- A fixed vendor for skills, platform, or model provider.

## 9. How to use this spec

- Resolve open questions through the wayfinder map `.scratch/new-global-architecture/map.md`; name tickets by title.
- Research tickets answer platform and repo facts before dependent decisions are made.
- Grilling tickets settle decisions with the developer; every resolution records an answer and, where it is architectural, an ADR.
- Child specs are authored as their tickets resolve. No child spec design is fixed by this parent beyond the invariants and requirements above.
- Release thresholds and acceptance evidence follow section 7; status becomes Accepted when the success criteria hold.

## 10. Sources

Original draft: `docs/drafts/Agentic Development Environment.md`, dated 2026-12-15. Platform docs read between 2026-12-09 and 2026-12-14: OpenCode agents, skills, permissions, configuration and policy precedence; Pocock skills README and invocation rules; Superpowers README and OpenCode install guide. Repo conventions: `docs/agents/issue-tracker.md`, `docs/agents/triage-labels.md`, `docs/adr/0001`–`0003`, `docs/linking.md`.
