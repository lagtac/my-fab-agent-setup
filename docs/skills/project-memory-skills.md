# Project memory skills

Four skills answer four questions about a project's files. You ask in plain words, and the agent picks the skill. Say the skill's name when you want it directly.

A fifth skill, `my-name-pane`, labels the tmux pane after the work the session took on: a roadmap row, a spec, or the session goal. It owns no file.

The terms _initiative_, _horizon_, and _release_ are defined in [GLOSSARY.md](../../GLOSSARY.md).

The routing rule lives in [`src/modules/skills/my-setup-project-memory/project-memory.md`](../../src/modules/skills/my-setup-project-memory/project-memory.md). The `my-project-memory-setup` skill appends it to a project's `AGENTS.md` or `CLAUDE.md`. This page explains the loop to a person; the rule says what to do and when.

| You ask                                       | Skill                     | File it owns |
| --------------------------------------------- | ------------------------- | ------------ |
| Where are we? What is next? What is blocked?  | `my-status`               | `STATUS.md`  |
| Log the day, read it back, or find a decision | `my-worklog`              | `WORKLOG.md` |
| Update the roadmap, add or move an initiative | `my-roadmap-management`   | `ROADMAP.md` |
| Add a changelog entry, cut a release          | `my-changelog-management` | `CHANGELOG.md` |

## The split

The project-memory skills own four files and nothing else:

- **STATUS.md** holds the current work view: present state, active work, blockers, and queued work.
- **ROADMAP.md** holds the investment decision: which initiatives are funded, over a rolling horizon.
- **WORKLOG.md** holds the daily narrative: what happened, why, and what comes next.
- **CHANGELOG.md** holds the release record: what each release changed for users and operators.

The issue tracker is separate. Tracker skills own specs, tickets, blocking edges, and triage state; the project-memory skills neither read nor modify tracker state. A project-memory file may link to a spec or tracker item, but it never copies or renders tracker state.

## A normal day

1. **Start with "what is next".** `my-status` prints every item in `Next` from `STATUS.md`, each with a link.
2. **Mark the item started.** `my-status` moves it to `Active` in `STATUS.md`. Tracker updates, if any, stay with the tracker skills.
3. **Work.** Mid-flight status changes go to `STATUS.md` through `my-status`. The roadmap row changes only when the initiative itself changes.
4. **Ship.** The change lands on main. If it completes a roadmap initiative, remove the row and suggest a release. `my-status` removes the finished item from `STATUS.md`, and the changelog records what users get.
5. **End with "log the day".** `my-worklog` appends today's heading and the session's bullets. A `Decision:` line records a choice and its reason. A `Handoff:` line names what the next session should pick up.
6. **Next morning**, "where are we" shows `STATUS.md`, its age, and the current status.

The day is a loop. "Next morning" returns to the first step.

```mermaid
flowchart LR
    A["1 what is next"] --> B["2 start<br/>STATUS.md update"]
    B --> C["3 work"]
    C --> D["4 ship<br/>row rolls off; release suggested"]
    D --> E["5 log the day"]
    E -->|next morning| A
```

## What each file holds

- **`STATUS.md`** is the status record owned by `my-status`. It holds one sentence of present state, then active work, blockers, and next work. Every line links to its source or reference. The `Updated:` date tells you when it was last edited. It is maintained directly by `my-status` from the session's stated changes, not rendered from the issue tracker.
- **`WORKLOG.md`** is the narrative, one heading per day, newest last. It is append-only, so earlier days stay as written. It holds what you did, the decisions, and the handoffs.
- **`ROADMAP.md`** is the forward index of initiatives over `Now`, `Next`, and `Later`. A row is one initiative: what changes for the user, and a link to its spec. Confidence is an optional note. A shipped initiative rolls off; the changelog is its record. Blocking edges stay outside the roadmap, with the tracker or the linked specs.
- **`CHANGELOG.md`** is the backward record of releases. A release is a date-named section, cut by hand. Entries are generated from Conventional Commits and then edited into user language. Internal work gets no entry.

## The roadmap row and the status item

The roadmap row and the status item move on different clocks. The roadmap orders investment; `STATUS.md` records current work. Their present tense agrees: a row is `Now` while its item is `Active` in `STATUS.md`. Tracker state is independent and belongs to the tracker skills.

```mermaid
stateDiagram-v2
    state "Later" as L
    state "Next" as N
    state "Now" as W
    [*] --> L: initiative agreed
    L --> N: queued
    N --> W: work starts
    W --> N: deprioritized
    W --> [*]: shipped, row removed
```

A row enters after you agree to the initiative. The horizon is the schedule; there is no promotion ceremony. When the initiative ships, the row leaves. The changelog records the release when one is cut.

## Where does this go?

- A refactor, test, lint pass, or internal doc note → the worklog.
- A user-visible fix, a changed default, or a deploy change such as an env var or port → the changelog.
- A removed feature → the changelog `### Removed` entry.
- A whole initiative → a roadmap row linking its spec, plus a changelog entry when it ships.
- A decision → the worklog `Decision:` line, with a link to the doc that argues it.
- A status change → `STATUS.md` through `my-status` (`Active`, `Blocked`, `Next`, or removal).
- A ticket or dependency change → the issue tracker, through the tracker skills.

## Adopting the skills in a project

The skills are global; the routing rule is opt-in.

1. **Run `my-project-memory-setup` in the project root.** It appends the routing rule to `CLAUDE.md` or `AGENTS.md`.
2. **Run "where are we".** When no status file exists, the agent offers to create `STATUS.md`. Accept, or ask for the first edit.
3. **Log the first day.** "Log the day" writes today's heading and the session's bullets.
4. **Keep the defaults or declare your own.** Put the paths in `AGENTS.md` or `CLAUDE.md` when they differ:

   ```markdown
   ## Workflow files

   - Status: `docs/STATUS.md`
   - Worklog: `docs/WORKLOG.md`
   - Roadmap: `ROADMAP.md`
   - Changelog: `CHANGELOG.md`
   ```

Issue tracker setup stays with the tracker skills.

A project that already keeps a status file, worklog, roadmap, or changelog under another name keeps it. The skills reuse that file and its shape, and never create a second one.

## Habits that keep the files useful

- Ask the skill instead of editing the files by hand, so the shape stays consistent.
- Keep `STATUS.md` lines as links. A copied fact goes stale in one of its two homes.
- Keep roadmap rows on initiatives. A work item belongs in `STATUS.md` or its spec, not in the roadmap.
- Log the day before you stop. A handoff written tomorrow loses the detail you had today.
- Cut a release when you want to report what changed. The date is the version.
