---
name: my-roadmap-management
description: >
  Use when updating ROADMAP.md — adding an initiative, moving it between the
  Now/Next/Later horizons, or recording that an initiative shipped. Trigger on
  "update the roadmap", "add to the roadmap", "move X to next", "X shipped",
  "we finished X", and "what are we investing in". Records investment; releases
  belong to the changelog.
---

# Roadmap Management

A roadmap answers one question: what are we investing in over the next while? It is a forward-looking index of **initiatives** over a rolling **horizon**. It is not a work tracker.

The roadmap is an investment decision. Work execution lives in specs, plans, or tickets, handled by a tracker or workflow skill if the project uses one, and release history lives in the changelog.

- **Roadmap** — the investment decision. One row per initiative, ordered by horizon.
- **Changelog** — the release record. What each release changed for users.

A roadmap row links one spec. It does not copy work item state, and it never becomes a done-list.

## Adapting to the project

The paths and horizon names below are defaults. Read `../my-setup-project-memory/lifecycle.md` for the shared rules: file path, link discipline, and file conventions. The roadmap is the file that already holds the project's forward index.

An existing roadmap may use a different shape: a feature-status machine (💭 📋 🚧 ✅), a done-log, or a flat checklist. In a project you do not control, follow it as-is. In your own projects, stop and report the mismatch. The user decides whether to keep it or migrate it.

When the project has no roadmap, create `ROADMAP.md` on the first **edit** request. Use this shape: the front-matter, a one-line intro, the horizon headings, and the row. A question gets an answer and an offer to create it.

```markdown
---
skill: my-roadmap-management
---

# Roadmap

What we are investing in over the next while.

## Now

- **<Initiative>** — <one sentence: what changes for the user>. [spec](<path to the spec>)

## Next

## Later
```

The front-matter names the skill that owns the file, and every lifecycle file carries the same block. The rest of the file conventions (the `project lifecycle` listing in `AGENTS.md`, "no project here") are in `../my-setup-project-memory/lifecycle.md`.

## Files

- The row links its spec directly. Use the link a row already carries, and ask when neither the row nor the user names the spec path.
- `CHANGELOG.md` — owned by `my-changelog-management`. This skill only suggests a release cut; it never edits that file.

## Horizons

Default: `Now` · `Next` · `Later`. A row sits in exactly one. Match a project's own horizon names when its roadmap already uses them, such as "This quarter / Next quarter / Later".

- **Now** — the work is being done, or is next in line. This mirrors the status view's `Active`, so a row whose work waits on a human is `Next`, not `Now`.
- **Next** — agreed and queued. Not started.
- **Later** — worth doing, not scheduled.

The horizons are investment order. The status view's `Active`, `Blocked`, and `Next` are execution states; only `Now` mirrors `Active`.

**Confidence** is an optional annotation, not a horizon. Add `[confidence: low]` (or `medium`, `high`) only when a row's commitment is genuinely uncertain, usually in `Later`. Omit it when it adds nothing.

## Decision table

Look up the situation, then jump to the rule.

| Situation                                    | Edit                                                   | Rule                                  |
| -------------------------------------------- | ------------------------------------------------------ | ------------------------------------- |
| User agrees to a new initiative              | Add a row under a horizon; link the spec if one exists | 3                                     |
| Priority shifts                              | Move the row between horizons                          | 4                                     |
| Spec written for a queued row                | Add the spec link                                      | 5                                     |
| The initiative's work landed on main         | Remove the row; suggest cutting a release              | 6                                     |
| Scope or framing changed                     | Edit the row in place                                  | 7                                     |
| One initiative splits into separate outcomes | Split into rows                                        | 7                                     |
| An idea is dropped before work starts        | Delete the row                                         | 7                                     |
| One work item blocks another                 | Nothing — dependencies are not recorded here           | 8                                     |
| Refactor, test, lint, or internal docs       | Neither file                                           | `my-changelog-management` Scope check |
| A user-visible change with no initiative     | Changelog only                                         | `my-changelog-management`             |

If a request fits no row, ask the user. A speculative roadmap row is noise.

## Rules

### 1. Read the roadmap before editing

Open `ROADMAP.md` and find the horizon section the row belongs to. Check the open rows against rule 9's order: outcome, then link, then confidence. If some rows order those fields differently, ask once, before the requested edit: "N open rows put the fields out of order, so they read badly cold. Rewrite them now, in a separate commit?" Ask at most once per session.

- **On yes:** rewrite every open row to rule 9's order, in one commit of its own, before the requested edit. Read a row's linked spec when the row alone does not say the outcome. Keep every number.
- **On no:** do the requested edit only. Trim each row you touch to rule 9's order.

### 2. Identify the change

Look up the user's request in the decision table and jump to the rule it points to. The table is the source of truth for which file to touch.

### 3. Add an initiative

A row goes in only after the user has agreed to the initiative in conversation. Casual mentions and brainstorm tangents do not earn a row.

An initiative is one outcome. A themed bundle of unrelated tickets is not a row; it stays outside the roadmap, and any single item that is real investment gets its own row.

- Choose the horizon. Default to `Next` unless the user says otherwise.
- Number the row only when the roadmap already numbers rows. Never reuse a number.
- Write the title in outcome language: what changes for the user, not the name of an internal step.
- Write one sentence of what the user gets.
- Link the spec if it exists. A row without a spec says `no spec yet`; the spec is the next step, not a precondition for the row.
- Add `[confidence: low]` only when the commitment is genuinely uncertain.

```markdown
- **<Initiative name>** — <one sentence: what changes for the user>. [spec](<path to the spec>)
- **<Initiative name>** — <one sentence>. no spec yet [confidence: low]
```

An icon is optional. Keep the one the file already uses, or use none.

### 4. Move a row between horizons

Edit the horizon and nothing else. A row moving to `Now` without a spec is allowed, but say so in one line: "This is now active without a spec. Write one?" Discovery work in `Now` is legitimate.

### 5. Add a spec link

When a spec exists, add the link, following the link discipline in `../my-setup-project-memory/lifecycle.md`.

### 6. Ship and roll off

When the initiative's work has landed on the main branch (verify with `git log` if unsure), **remove the row**. The changelog release is the record. There is no ✅ row and no done-list.

Then say one line: "An initiative shipped. Cut a release?" This is a suggestion, not a mandate.

If the user says yes, hand off to `my-changelog-management`. This skill does not edit `CHANGELOG.md`, and it does not require a same-commit pair.

### 7. Reframes, splits, and deletions

- **Reframe** — edit the row in place. Change the title only when it named an internal step rather than the outcome.
- **Split** — one initiative becomes two independently valuable outcomes. Give each its own row. When the pieces only make sense together, it is one initiative with several deliverables, and their breakdown belongs outside the roadmap.
- **Delete** — drop a `Next` or `Later` row that is off the table. No changelog note; the work never shipped.

### 8. Dependencies are not roadmap content

The roadmap expresses priority only, through the horizon. Dependency details belong to the linked specs or to a tracker or workflow skill if the project uses one, not the roadmap.

Do not add a `Depends on` column. Do not write prose edges such as "blocked by row 4b". Do not reorder horizons to encode a dependency. When a reader needs the blocking relation, link the spec.

### 9. Row content discipline — index, not archive

A roadmap row is an index entry. The linked spec is the source of truth. Keep each row to:

- **Outcome** — what changes for the user, in one sentence.
- **Link** — the spec, or `no spec yet`.
- **Confidence** — only when it matters.

Name no tickets and no ticket range. A `#NN` belongs in a tracker or workflow skill; the row links its one spec, or says `no spec yet`.

Target one outcome sentence, the link, and confidence when it matters. When a rendered row runs past three lines, trim it. Metrics, commit SHAs, per-phase history, and full verdict reasoning stay in the linked spec.

Why: only the spec is maintained as ground truth, so an oversized row silently goes stale and contradicts its own link.

### 10. Commit discipline

When the session asked for commits, a roadmap-only edit gets one commit:

- `docs(roadmap): add <initiative>`
- `docs(roadmap): move <initiative> to <horizon>`
- `docs(roadmap): drop <initiative>`

There is no paired changelog commit; strategy and releases are decoupled. The rest of the commit rule is in `../my-setup-project-memory/lifecycle.md`.

### 11. Cross-check the row you touched

Edit-scoped only:

- The horizon is one of the defined names.
- The spec link resolves.
- The row is outcome plus link, at index level. It names no ticket.
- No ✅ row or done-list has crept back in.
- The markdown table or list is still well-formed.

Skip broad audits unless the user asks for a roadmap audit.
