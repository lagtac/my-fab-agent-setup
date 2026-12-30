---
name: my-status
description: >
  Status: own, read, and update `STATUS.md`, the project's snapshot of present
  state, active work, blockers, and next work. Trigger on "where are we",
  "what's next", "what's left", "what's in flight", "what's blocked", and
  "status", or when work starts, blocks, splits, or finishes.
---

# Status

`STATUS.md` answers two questions from one small file: where the project stands, and what comes next. `my-status` is its sole owner. It maintains `STATUS.md` directly and does not read or modify work items, tickets, or plans outside it; tracker or workflow skills own those.

## The file

Read `../my-setup-project-memory/lifecycle.md` for the shared rules: file path and file conventions. The status file holds present state, active work, blockers, and next work.

## 1. Where are we

Read `STATUS.md` and print its four sections, then the `Updated` date.

Check the file against its own shape:

- `Active`, `Blocked`, and `Next` each hold their items.
- Every item links to its source or reference.
- `Updated` is a real date.

Compare `Updated` with the newest commit on the default branch, `git log -1 --format=%cs`. When the file is older, add one line: "The status file is older than the last commit, so it may be stale."

Done when the four sections print, the shape checks pass, and the stale line appears when it applies.

## 2. What is next

Print every item in `Next`, in file order, each with its link. `Next` is the explicit list of work queued after current work; do not reorder or filter it.

To change the list, update `STATUS.md` with the change the user asks for, then print it.

Done when every item in `Next` is printed with its link.

## 3. Refresh after a change

When the user starts, blocks, splits, finishes, or adds work, update `STATUS.md` directly. Do not change work items or tracker state; tracker or workflow skills own them.

- **Started:** move the item to `Active`.
- **Blocked:** move the item to `Blocked` and name what it waits for.
- **Split:** replace the parent item with its children, or name the parent with its children in `Present state` when the children carry the work.
- **Finished:** remove the item from the status sections.
- **New candidate:** add the item to `Next`.

Set `Updated:` to today on every edit. Keep every line linked to its source.

Done when `STATUS.md` is updated and every line links.

## 4. Reconcile with the roadmap

When the project has a roadmap (`ROADMAP.md`, or the path `AGENTS.md` declares), read it and check three things:

1. No row lists a bare `#NN`. A row carries one outcome and one spec link, or `no spec yet`.
2. Each `Now` row either links an existing spec or says `no spec yet`.
3. Every `Now` row has a matching `Active` item, and every `Active` item has a matching `Now` row.

Report each mismatch in one line. Fix `STATUS.md` where it is wrong. Name the roadmap row and ask before editing `ROADMAP.md`, because the horizon is an investment decision.

Done when all three checks pass, or every mismatch is reported.

## 5. Create the file

Create on the first edit request, using the shape below. A question gets an answer from `STATUS.md` when it exists, or an offer to create it when it does not. File conventions (front-matter, the `project lifecycle` listing in `AGENTS.md`, "no project here") are in `../my-setup-project-memory/lifecycle.md`.

Done when the file exists at the resolved path with all four sections.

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

- <Item> — [<source>](<path or URL>)

## Blocked

- <Item> — waits for <what> — [<source>](<path or URL>)

## Next

- <Item> — [<source>](<path or URL>)
```

- `Updated:` is the date the file was last edited.
- `Active` lists work in progress. `Blocked` names what each item waits for.
- `Next` lists the queued work in order.
- `<source>` is a spec, plan, tracker item, or other reference; a tracker is not required.
- `my-status` owns this file. It is not generated from tracker state, and no other skill edits it.
- `Active`, `Blocked`, and `Next` are execution states. The roadmap's `Now`, `Next`, and `Later` are investment horizons, and `Now` mirrors `Active`.
