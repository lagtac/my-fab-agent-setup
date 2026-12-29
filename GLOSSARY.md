# Project memory skills

The vocabulary shared by the project-memory skills that manage a project's roadmap, changelog, status, and worklog. It keeps strategy, execution, and the release record from collapsing into one another.

## Language

**Roadmap**:
A forward-looking index of initiatives over a rolling horizon.
_Avoid_: feature tracker, backlog, ticket list

**Initiative**:
One outcome the team intends to deliver, written as a single roadmap row.
_Avoid_: feature, ticket, task

**Horizon**:
The investment bucket a roadmap row sits in: `Now`, `Next`, or `Later`. `Now` mirrors a ticket's `Active` state; the other horizons are investment order, not execution state.
_Avoid_: status, phase, tier

**Ticket state**:
The tracker's execution state for a ticket: `Active` (started and unblocked), `Blocked` (waits on something else), or `Next` (open, unblocked, unclaimed). It is not a horizon.
_Avoid_: status, phase

**Confidence**:
An optional note on how sure it is that an initiative ships as described.
_Avoid_: status, priority

**Tracker**:
The system that owns specs, tickets, blocking edges, and triage state.
_Avoid_: roadmap, backlog

**Changelog**:
A backward-looking, append-only record of what each release changed for users and operators.
_Avoid_: history, commit log

**Release**:
A date-named, human-cut window in the changelog. It is not a git tag.
_Avoid_: version, tag, deploy

## fab configuration

**Fab file**:
A TOML or JSON document written in the fab schema.
_Avoid_: profile file, config file (when referring to either role)

**Profile**:
A **fab file** selected as a composable unit. Its primary content is its own
lists — **rules** first, then agents, commands, skills, and assets — written
directly; a `profiles` reference is a secondary shortcut that reuses other
profiles.
_Avoid_: preset, template, config

**Config**:
A **fab file** loaded as a configuration layer through discovery or `--config`.
_Avoid_: profile (unless the same file serves both roles)

**Composition**:
The layered and reference-resolved **artifacts** produced from **fab files** for one fab run.
_Avoid_: build, output

**Module**:
A source file or directory under the configured modules prefix.
_Avoid_: artifact, resource

**Artifact**:
A **module** selected by a **composition** for installation into a **harness** layout.
_Avoid_: module, asset (for unselected sources)

**Harness**:
An agent runtime or application whose configuration layout fab targets, such as OpenCode or Claude Code.
_Avoid_: client, platform

**Harness adapter**:
The manifest and layout that map **artifacts** onto one **harness**.
_Avoid_: driver, plugin

**Default harnesses**:
The harnesses a fab run targets when none are named on the command line.
_Avoid_: default target, implicit harnesses

**Kind selection**:
Choosing which artifact kinds a fab run synchronizes — rules, agents,
commands, skills, assets, or all of them. A partial selection leaves the other
kinds untouched, including their installed files and install records.
_Avoid_: profile selection, filter

## Rules

**Rule**:
One prose directive the agent follows. It states what to do; a permission or a
script enforces it (ADR-0005). Not a skill (a procedure) or a permission (a
control).
_Avoid_: instruction, prompt

**Rule module**:
The file that groups **rule**s; the composition unit selected by a **profile**.
_Avoid_: rule, ruleset, instruction file

**Instruction**:
A rule as the harness renders it into the composed instruction file — `AGENTS.md`
for OpenCode, `CLAUDE.md` for Claude Code.
_Avoid_: rule (when you mean the installed file)

**Rules region**:
The fab-owned, marker-delimited block inside the instruction file, bounded by
`<!-- fab:rules:start -->` and `<!-- fab:rules:end -->`. fab regenerates only
this block; everything outside it is hand-authored and preserved.
_Avoid_: section (a heading-delimited block a skill owns)

**Global rule**:
A rule that loads in every session, independent of the project. It lives in
`rules/core/`. Not the same as global *scope* (the harness-global install target
in fab).
_Avoid_: default rule, universal rule

**Context rule**:
An opt-in rule module for one kind of work — research, writing, or a language.
The coding context combines engineering and terminal rules with the `my-coding`
skill. Selected per project. Not the LLM context window.
_Avoid_: profile, layer

**Promotion**:
The act of making a candidate **rule** permanent or dropping it after the
evidence threshold clears.
_Avoid_: adoption, graduation, approval
