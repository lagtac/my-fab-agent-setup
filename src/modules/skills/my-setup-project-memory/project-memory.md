## Project memory

Four files record the project. Each answers one question:

- `ROADMAP.md`: where the project is going.
- `STATUS.md`: where it is now.
- `WORKLOG.md`: what happened, and why.
- `CHANGELOG.md`: what changed for users in each release.

### Route each fact

Write each fact to one file, and link it from the others.

| The fact                                              | File           | Skill                     | Written when                                     |
| ----------------------------------------------------- | -------------- | ------------------------- | ------------------------------------------------ |
| An initiative decision                                | `ROADMAP.md`   | `my-roadmap-management`   | agreed, reordered, or ships                      |
| A project status change (started, blocked, finished)  | `STATUS.md`    | `my-status`               | work starts, blocks, splits, lands, or closes    |
| The day's work, decisions, and handoffs               | `WORKLOG.md`   | `my-worklog`              | you log the day or a handoff                     |
| A user-visible change                                 | `CHANGELOG.md` | `my-changelog-management` | a user-visible change lands, or a release is cut |

When a request names no single file (for example, "update project memory"), update all four files, routing each fact to its file and leaving a file unchanged when nothing new belongs there. Asking which file stalls the common request.

A roadmap row is one initiative with one outcome and a spec link, or `no spec yet`. Work items and dependencies live outside these four files; the project-memory skills do not read or modify them. The worklog records refactors, tests, lint, and internal docs when you log the day or a handoff.

`STATUS.md` is owned by `my-status`, which updates it directly when work starts, blocks, splits, lands, or closes. No other skill edits it.

### Read the present before you plan

Before you plan work in a project with a `STATUS.md`, read it. If it looks stale, refresh it with `my-status` first. A plan built on a stale view starts from work that is already done. Done when the plan starts from the current status.
