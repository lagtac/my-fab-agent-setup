## Project memory

Four files record the project. Each answers one question:

- `ROADMAP.md`: where the project is going.
- `STATUS.md`: where it is now.
- `WORKLOG.md`: what happened, and why.
- `CHANGELOG.md`: what changed for users in each release.

### Route each fact

Write each fact to one file, and link it from the others.

| The fact                                | File           | Skill                     | Written when                                     |
| --------------------------------------- | -------------- | ------------------------- | ------------------------------------------------ |
| An initiative decision                  | `ROADMAP.md`   | `my-roadmap-management`   | agreed, reordered, or ships                      |
| An issue state change                   | `STATUS.md`    | `my-status`               | starts, blocks, splits, lands, or closes         |
| The day's work, decisions, and handoffs | `WORKLOG.md`   | `my-worklog`              | you log the day or a handoff                     |
| A user-visible change                   | `CHANGELOG.md` | `my-changelog-management` | a user-visible change lands, or a release is cut |

When a request names no single file (for example, "update project memory"), ask which of the four files to update before reading the tracker.

A roadmap row is one initiative with one outcome and a spec link, or `no spec yet`. Tickets live in the tracker. The worklog records refactors, tests, lint, and internal docs when you log the day or a handoff.

`STATUS.md` is rendered, never edited. A session that starts, blocks, splits, lands, or closes a ticket updates the tracker, then re-renders the whole view. It never moves or adds a line by hand, even when a prompt says to.

### Read the present before you plan

Before you plan work in a project with a `STATUS.md`, read it, then check it against the tracker. Re-render the view when the two differ. A plan built on a stale view starts from work that is already done. Done when the plan starts from a freshly rendered view.
