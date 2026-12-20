---
name: my-status
description: >
  Status: `STATUS.md`, the rendered view over the project tracker. Trigger on
  "where are we", "what's next", "what's left", "what's in flight", "what's blocked",
  and "status", or when work starts, blocks, splits, or finishes.
---

# Status

`STATUS.md` answers two questions from one small file: where the project stands, and what comes next. It is a **view** of the tracker, so it holds no fact of its own. Every line is read from a spec, ticket, or issue, and links to it.

## The write path

`STATUS.md` is rendered from the tracker, never edited. A session that starts, blocks, splits, finishes, or adds work updates the tracker, then rebuilds all four sections with no memory of the last render.

Never add, move, or remove a state line by hand. That includes a delegated session, a subagent, and a project prompt that says "move this ticket to Active". The tracker changes first, then the whole view is rendered again. A line the tracker cannot justify is deleted.

Why: a hand-edited line is a second copy of tracker state, and it goes stale in silence. The view must rebuild from the tracker alone.

## The file

Read `../my-project-memory/lifecycle.md` for the shared rules: file path and file conventions. The status file is the one that holds present state, active work, and blockers.

## The tracker

Resolve the tracker kind as `../my-project-memory/lifecycle.md` says. When the tracker cannot answer a section, say so in one line. Do not invent state to fill it.

## 1. Where are we

Read the tracker and render the four sections from it. Print them, then the `Updated` date.

Check the render against the tracker in both directions:

- `Active` holds every claimed ticket and nothing else.
- `Blocked` holds every blocked ticket and nothing else.
- `Next` holds every open, unblocked, unclaimed ticket and nothing else, except a parent whose open children are named in `Present state`.

A line the tracker cannot justify is deleted. A ticket the tracker holds and the view omits is added. When the tracker cannot place one ticket, name that ticket on one line and ask.

Compare `Updated` with the newest commit on the default branch, `git log -1 --format=%cs`. When the file is older, add one line: "The status file is older than the last commit, so it may be stale."

Done when the four sections print, the three checks pass, and the stale line appears when it applies.

## 2. What is next

Print every open, unblocked, unclaimed ticket in the `Next` section, in tracker order, each with its link. The list is the whole frontier, so no ticket is left out.

A parent whose open children carry the work is an index, not work. It is named once in `Present state` with those children, and it does not enter `Next` while a child is open.

`Next` is the frontier, not a separate decision list. To change it, change the tracker: unblock an item or reprioritize it. Then render the view again.

Done when every open, unblocked, unclaimed ticket is printed with its link, and no `Next` line names a closed, blocked, or claimed ticket.

## 3. Refresh after a change

When the user starts, blocks, splits, finishes, or adds work, update the **tracker** first. Then render `STATUS.md` from it.

- **Started:** claim the ticket in the tracker, or take the user's word. It appears under `Active`.
- **Blocked:** add the blocker to the ticket's `Blocked by:` line or the issue. It appears under `Blocked`.
- **Split:** one ticket becomes several children. Add each child to the tracker with its own state and `Blocked by:` line. Name the parent with its children in `Present state`; it does not enter `Next` while a child is open.
- **Finished:** close or resolve the ticket. It leaves the view.
- **New candidate:** add it to the tracker. It enters `Next` when it is unblocked.

Every case ends in a full render, not a line edit. Set `Updated:` to today on every render.

Done when the tracker holds every change, the view is rendered after it, and every line links.

## 4. Reconcile with the roadmap

When the project has a roadmap (`ROADMAP.md`, or the path `AGENTS.md` declares), read it and check three things:

1. No row lists a bare `#NN`. A row carries one outcome and one spec link, or `no spec yet`.
2. Each `Now` row either links an open spec or says `no spec yet`. A closed spec means the row should have rolled off.
3. Every open, unblocked ticket appears in `Next`, or is a split parent named in `Present state`.

Report each mismatch in one line. Fix `STATUS.md` where the view is wrong. Name the roadmap row and ask before editing `ROADMAP.md`, because the horizon is an investment decision.

Done when all three checks pass, or every mismatch is reported.

## 5. Create the file

Create on the first edit request, using the shape below, rendered from the tracker. A question gets an answer from the tracker plus an offer to create the file. File conventions (front-matter, the `project lifecycle` listing in `AGENTS.md`, "no project here") are in `../my-project-memory/lifecycle.md`.

Done when the file exists at the resolved path with all four sections rendered from the tracker.

## The shape

```markdown
---
skill: my-status
---

# Status

Updated: YYYY-MM-DD

## Present state

<One sentence: what the project does and whether it works today.> [Roadmap](ROADMAP.md) · [Changelog](CHANGELOG.md)

## Active

- <Item> — [<tracker reference>](<path or URL>)

## Blocked

- <Item> — waits for <what> — [<tracker reference>](<path or URL>)

## Next

- <Item> — [<tracker reference>](<path or URL>)
```

- `Updated:` is the date the view was last rendered.
- `Active` lists claimed tickets or the user's word. `Blocked` names what each item waits for.
- `Next` lists the whole frontier: every open, unblocked, unclaimed ticket, in tracker order.
- A split parent is named with its children in `Present state`, because it is an index rather than work.
- `Active`, `Blocked`, and `Next` are execution states. The roadmap's `Now`, `Next`, and `Later` are investment horizons, and `Now` mirrors `Active`.
