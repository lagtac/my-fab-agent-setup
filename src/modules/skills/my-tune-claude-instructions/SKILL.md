---
name: my-tune-claude-instructions
description: >
  Use when the user wants to audit or tune Claude instruction files (CLAUDE.md,
  AGENTS.md, agent definitions, command templates, skill files) for
  literal-instruction-following models (Opus 4.7 and every later model). Trigger
  on "my agents got worse on the new model", "make my prompts more specific",
  "audit my global setup", or /my-tune-claude-instructions (optionally with a path).
argument-hint: "[path]"
---

# Tune Claude Instructions

Audit and tune Claude instruction files for **literal-instruction-following** models. Opus 4.7 was the first; every later model behaves the same way. These models follow prompts as written and allocate less reasoning to tasks that look simple, so vague templates that worked on older models now produce shallow output.

The fix is **specificity**: enumerate scope, put reasoning before conclusions, specify output format. Grade each file against the rubric in `references/grading-rubric.md`, propose targeted edits, and wait for approval before writing.

## Arguments

`$ARGUMENTS` — parse for an optional path. Any other words describe what the user wants from the audit; keep them as its focus.

- **No path (default)** — audit the instruction files under the current working directory.
- **A path** — audit the files under that directory instead, for example a plugin or a global setup that lives in another repository (`~/projects/claude-setup`). If the user names a plugin or folder in words instead, find its path first (`find ~ -maxdepth 4 -type d -name "<name>"`) and confirm it in one line before auditing.

For the user's global setup, or a path that is `~/.claude` itself, ask which folder holds the real files. When `~/.claude/CLAUDE.md` is a symbolic link, suggest the repository it points into (`git -C "$(dirname "$(readlink -f ~/.claude/CLAUDE.md)")" rev-parse --show-toplevel`): step 1's search skips symbolic links, and edits made in the repository can be committed. When the arguments hold `--global`, say that this skill takes a path instead, and ask this question.

## Scope: directive content, wherever it lives

This skill audits **directive content** — the parts of a file that tell Claude what to do, how to reason, what to output. Directive content includes:

- Prompt templates (agents, commands, skills) — the obvious case.
- Instruction-style passages embedded in `CLAUDE.md` / `AGENTS.md` / `.claude/docs/*.md` — e.g. *"Always use Form Requests, not inline validation"*, *"Follow Red-Green-Refactor"*, *"When the user asks X, do Y"*.

It does **not** audit **pure context** — build-command tables, architecture diagrams, env-var lists, API references, file inventories. Pure context has no S/R/F surface; grade only the directive passages within a file, not the whole file by filename. A `CLAUDE.md` is rarely all-directive or all-context — separate the two as you read.

Complementary skill: `claude-md-management:claude-md-improver` audits content **completeness** on a different rubric (commands current? architecture covered? gotchas captured?). Run that to fix gaps; run this to fix vagueness in directives that are already present. The two are orthogonal — neither replaces the other.

## Steps

### 1. Discover instruction files

Run the discovery script, which lists the project's instruction files and
skips vendored, build, and state directories (`node_modules`, `vendor`,
`.git`, `.claude/plugins`, `.claude/projects`, and `.claude/worktrees` — the
last holds copies of the same files). When the path you audit is itself inside
a worktree, pass `--keep-worktrees`.

```bash
python3 "<path to this skill>/scripts/discover-instruction-files.py" <path>
```

With no `<path>`, the current directory is searched. The skill's supporting
files matter most. A dispatch prompt such as `code-reviewer-prompt.md` reaches
its subagent whatever the agent file says (Pattern G), so grade it like an
agent file.

When the path is a single file, grade that file. When it is a folder where the
script lists nothing, such as a folder of output styles, grade each `.md` file
directly in it.

Audit only files the user wrote. Drop copies, caches, and files synced or
installed from elsewhere, and name the folders you dropped in one line.

### 2. Read and grade each file

Apply the rubric in `references/grading-rubric.md` to every discovered file. The rubric covers reading discipline, directive-vs-context separation, the S/R/F dimensions with examples, dispatcher handling, and the severity ladder. Both grading paths use the same rubric so results are comparable.

- **1–5 files**: grade inline. Read each file, apply the rubric, hold the results in memory keyed by path.
- **6+ files**: fan out to parallel Haiku subagents — see step 3.

Either path produces the same `{path, s, r, f, severity, why}` shape, which feeds the step 4 audit table. The rubric's tool, harness, consistency and prose checks do not add columns. They raise the severity and are named in `why`.

After grading each file on its own, compare the files with each other (main session only; a single-file grader cannot see this). Look for a rule stated two ways in two files, a copied block that has drifted from its source, and a skill that sends work to an agent whose own instructions disagree with it. Each such pair is a finding on both files.

### 3. Dispatch (6+ files, unless grading inline)

Skip this step entirely when grading 5 or fewer files, or when step 2 chose inline grading for a thorough review — spawn overhead exceeds the savings, and step 5 typically re-reads the source anyway when drafting fixes. The threshold exists because parallelism only pays off once there's enough work to amortise the overhead.

Make one `subagent` tool call per file in a **single message** so they run concurrently. Use `agent: "general"`.

Each subagent gets this prompt — substitute `<RUBRIC_PATH>` for the absolute path to `references/grading-rubric.md` inside this skill's directory (resolve from the running SKILL.md's location), and `<PATH>` for the file being audited:

```
Read the grading rubric at <RUBRIC_PATH>, then audit the Claude instruction file at <PATH> using that rubric.

Return ONE JSON object on a single line, no prose, no code fences:
{"path": "<PATH>", "s": "✅"|"⚠️"|"❌"|"n/a", "r": "✅"|"⚠️"|"❌"|"n/a", "f": "✅"|"⚠️"|"❌"|"n/a", "severity": "OK"|"Low"|"Medium"|"CRITICAL", "why": "<one short sentence justifying the grades>", "problem_passages": ["<short quoted excerpt under 200 chars>", ...]}

problem_passages: quote up to 3 short excerpts from the audited file that drove any ⚠️ or ❌ grade. The orchestrator uses these as hints when drafting fixes. Empty array `[]` for OK files.
```

Wait until every subagent has returned. Then aggregate the returned JSON rows into a single in-memory list keyed by path before assembling the step 4 table. If any subagent returns malformed JSON or fails, grade that one file inline rather than retrying — one bad row shouldn't block the rest. The fix-proposal phase (step 5) may need to re-read files for accurate diffs; `problem_passages` is a hint, not a substitute for the source.

### 4. Output the audit table before any edits

Match this format. One row per file. Severity comes from the ladder in `references/grading-rubric.md`.

```markdown
## Claude Instructions Audit

| File | S | R | F | Severity | Why |
|---|---|---|---|---|---|
| `commands/commit.md` | ❌ | ❌ | ❌ | CRITICAL | Two-line template; produces single-commit dumps with vague messages |
| `agents/code-reviewer.md` | ✅ | ⚠️ | ✅ | Medium | Reasoning prompt is implicit ("be thorough"); needs explicit "show reasoning before verdict" |
| `commands/clean-gone-branches.md` | ✅ | n/a | ✅ | OK | Workflow command; reasoning not applicable |
| `skills/dev-reports/SKILL.md` | ✅ | ✅ | ✅ | OK | — |
| `.claude/docs/frontend.md` | ✅ | n/a | n/a | OK | Directives concrete (`pnpm`, semantic-class rule paired with rationale); no output prompts to grade |
| `.claude/docs/conventions.md` | ⚠️ | n/a | n/a | Low | Two directives use "when appropriate" / "be concise"; rest concrete |
| `CLAUDE.md` (dispatcher) | n/a | n/a | n/a | OK | dispatcher |
```

Print the table first, then propose fixes. The user should be able to scan it and scope the change down ("only fix the CRITICAL ones for now").

### 5. Propose fixes per non-OK file

Read the fix-pattern catalog in `references/fix-patterns.md` and pick from it. Show a diff (or, for a full rewrite, the new file content). Wait for explicit user approval before applying any edit.

### 6. Apply approved edits and re-grade

Use the Edit tool for surgical changes; use Write only for full rewrites of CRITICAL files. After editing each file, re-grade it inline and confirm the severity dropped.

If the user wants a durable record, offer to write the audit table plus applied-fixes summary to a path the user names. There is no default path. Default off — only write when asked.

## Anti-patterns to avoid

- **Don't propose a shared preamble.** It's tempting to write one "specificity block" and prepend it everywhere. Don't — agents and commands have different jobs and over-shared boilerplate dilutes their actual instructions. Each file owns its standards.
- **Don't edit shared files without a confirmation per edit.** Confirm before each write to a file outside the current repository, and to a file of a global setup or a shared plugin even from inside its own repository: it affects every project that loads it.
