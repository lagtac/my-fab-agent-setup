# Lifecycle file conventions

The four project-memory skills — `my-roadmap-management`, `my-status`,
`my-worklog`, `my-changelog-management` — maintain four files. These
conventions hold for all of them. Read only the section you need.

## Resolve the file path

1. Read `AGENTS.md`, then `CLAUDE.md`. A declared path wins over every default.
2. Reuse the file the project already keeps under another name. Match by what
   it holds, not its name.
3. Fall back to the default at the repo root.

When a file might be the one and nothing confirms it, ask.

## Resolve the tracker

Read `AGENTS.md`, then `CLAUDE.md`, for the tracker kind. When neither
declares one, pick what the repo shows. Ask when neither is clear — the two
kinds use different commands.

- **Local markdown.** Specs at `.scratch/<slug>/spec.md`, tickets at
  `.scratch/<slug>/issues/NN-<slug>.md`. A ticket's `Status:` and `Blocked by:`
  lines drive state.
- **GitHub issues.** `gh issue list --state open` and `gh issue view <number>`.
  A blocker is a `Blocked by: #NN` line in the body; add it before rendering
  when a blocker exists only as prose.

## Link discipline

- Same-repo targets use a relative `.md` path; an `.html` path breaks the
  hosted view.
- Cross-repo targets use an absolute web URL.
- A moved or renamed doc: run `git grep` on the old path across the lifecycle
  files and `docs/`, and repoint every link.
- Before commit, run `scripts/link-check.py <file>`. Fix every `new` problem;
  list every `old` one to the user, one line each, and leave it. If the script
  is missing or exits `2`, check the new links by hand.

## File conventions

- Every lifecycle file opens with a `skill: <owning skill>` front-matter line.
  Write it on create, keep it on edit.
- On create, list the file under the `project lifecycle` heading in `AGENTS.md`.
- Create on the first edit request, not on a question. A question gets an
  answer and an offer to create.
- Outside a repo, say "no project here" and stop.

## Commits

When the session asked for commits, one Conventional Commits commit per file,
with only that file in it. When it did not, leave the edit in the working tree
for the user's `/commit`.
