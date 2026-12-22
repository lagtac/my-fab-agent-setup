# Fix-pattern catalog

Applied in step 5 of the `my-tune-claude-instructions` audit, when a file has a non-OK grade.

**Pattern A — Embed what the agent cannot load.** A subagent starts with its own file, the delegation prompt and whatever its harness loads for it. In Claude Code (checked on 2.1.310) that includes every `CLAUDE.md` file, unless the agent sets `omitClaudeMd: true`. It does not include the output style, the auto memory or the parent conversation. When auditing an agent that relies on rules from a source it does not load, such as review rules kept in a method's output style, copy those rules into the agent file. Do not copy rules from a `CLAUDE.md` file the agent already loads: the copy drifts from its source (Pattern K). *Why it works:* a rule the agent cannot load never reaches it, and a rule it already loads gains nothing from a copy.

**Pattern B — Replace vague directives with reasoning the output must contain.** Phrases like "use sequential thinking", "analyze deeply", "be thorough" ask for nothing a reader can check, and literal-following models pass over them. Replace them with a reasoning step that appears in the output, before the conclusion:
- "At each numbered stage, write what you checked and what it showed before moving on."
- "Before the verdict, write 2–4 sentences connecting your findings to the verdict."

*Why it works:* the newest models already reason internally, so a bare "think step by step" adds little. What still changes the result is making the reasoning part of the required output and placing it before the verdict: the model then cannot state a conclusion its written evidence does not support.

**Pattern C — Enumerate dimensions.** When a prompt says "analyze X", the output covers whatever the model lands on first. Enumerate:
- "Analyze for: (1) edge cases (empty/null inputs, boundary values), (2) error paths, (3) concurrency or shared-state assumptions, (4) integration points."

*Why it works:* the model now has a checklist of dimensions to address rather than a vague "analyze".

**Pattern D — Force checklist completeness.** Checklists in prompts get partially evaluated — the model picks the items that look interesting. Add:
- "Evaluate **every** item in the checklist below — do not skip items even when they appear inapplicable. Mark genuinely-inapplicable items as **N/A** with a one-line reason."

*Why it works:* it converts "review against the checklist" from optional advice into a per-item requirement.

**Pattern E — Add explicit abort conditions.** Destructive commands (push, delete, migrate, deploy) should enumerate the exact preconditions that stop execution rather than auto-recover. Example for a push command:
- "Stop and report if: (a) `git status` shows uncommitted changes — do not auto-stash; (b) the branch has no upstream — do not auto-set upstream; (c) local has diverged from upstream — do not force-push."

*Why it works:* a literal-following model executes what is written. If the prompt does not say "stop", the model fills in the gap with a guess. Abort conditions remove the guess.

**Pattern F — Add an output template.** When the format grade is ❌, paste a literal markdown skeleton showing every required heading. Don't just list section names in prose — show the actual template with `## Heading` lines, so the model emits matching structure.

*Why it works:* templates anchor structure deterministically; prose descriptions of structure get loosely interpreted.

**Pattern G — Require only tools the reader will have.** An agent's `tools:` line is not a promise. In 310 subagent transcripts on this machine (September 2026), subagents called `Bash` 7445 times, `Grep` once, and `Glob`, `LSP`, `Task` and `Agent` never. So treat `Grep`, `Glob` and `LSP` as unreliable in a subagent. A main session in auto mode can also lack `Grep` and `Glob`. Rewrite each such step as a `Bash` command.

Spawning is different. A subagent can spawn its own subagents (Claude Code v2.1.172 and later) only when its `tools:` line lists `Agent` and nesting is on; `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` turns it off. A prompt that spawns sub-agents from an agent whose `tools:` line lacks `Agent` cannot run. Add `Agent` to the line, or do the work in the agent itself.

Examples:
- "Use Grep to find every caller" → "Find every caller with Bash: `grep -rn '<name>' .`"
- "Spawn a sub-agent to read the diff", in an agent with no `Agent` tool → "Read the diff yourself with Bash: `git diff <range> -- <file>`, one file at a time."

Check two places. The agent file is one. The dispatch prompt that a skill or command builds for that agent is the other, and it matters more: it reaches the agent whatever the agent file says.

*Why it works:* a model with no tool for a step skips the step or invents a substitute, and nothing reports it. `Bash` is the one search tool that is always present.

**Pattern H — Resolve contradictions and state precedence.** When two instructions cannot both be followed, a literal model picks one, and not always the same one. Worked examples count as instructions, and an example usually beats the rule it breaks, especially one labelled "follow literally". Fix the losing side so both say the same thing. Where two sources may legitimately differ (a skill's defaults and a project's `CLAUDE.md`), add one sentence that names the winner:
- "The project's `CLAUDE.md` wins over every default here, including the bold rows of the table."

*Why it works:* the model no longer has to guess which instruction the author meant.

**Pattern I — Update harness assumptions.** Prompts go stale when the harness changes. Check each instruction that names a tool parameter, a command or a user interaction:
- A parameter the tool no longer has (for example `run_in_background` on an Agent tool whose subagents always run in the background). Replace it with the outcome: "Wait for the agent's result before step 4, and do nothing else until it arrives."
- A command that opens an editor or waits for input (`git rebase -i` without `GIT_SEQUENCE_EDITOR`, `reword`, `git commit` without `-m`). Replace it with a non-interactive form.
- A question to the user through `AskUserQuestion` with no fallback. Add one: "If `AskUserQuestion` is not available, print the plan, say what reply runs it, and end the turn."

*Why it works:* a literal model tries the stale step exactly as written; it hangs, fails, or improvises a substitute nobody reviewed.

**Pattern J — Calm the emphasis.** Replace ALL CAPS, "CRITICAL", "you MUST" and "NEVER" with a plain sentence and a reason, except for the one or two rules that truly override everything else. A persona line ("You are a senior engineer with 15+ years…") adds little; replace it with the task and the standard it must meet.

*Why it works:* the newest models respond strongly to emphasis. A shouted rule gets applied beyond its intended scope and crowds out the rules around it.

Patterns K–Q fix a failed prose check. Each one makes the file shorter.

**Pattern K — One rule, one home.** When a rule appears in two or more places in a file, keep the fullest statement where the model needs it. Delete the other copies, or replace each with a pointer ("see rule 2"). Across files, the copy that is not the source becomes a pointer, except a copy that Pattern A requires: its reader cannot load the source.

*Why it works:* copies drift apart. After one is edited, the model sees two versions and picks one (Pattern H).

**Pattern L — Move notes for the maintainer out.** The date a rule was added, a row or ticket number, a spec link, a count of past failures, and the story behind a rule are for the person who edits the file. Test each clause: would the model act differently without it? If not, it is a note, and evidence counts are notes. Move notes to the file's spec, design doc or commit message, and ask where when the project has none. Never delete a note that exists nowhere else without asking. Keep a reason that changes how the model applies the rule.

*Why it works:* the model reads a note as part of the instruction. It costs attention on every run, and the model may act on the history instead of the rule.

**Pattern M — Cut what the model already knows.** Delete general facts about a tool ("git keeps the history of every commit"), a claim that the file works for any project, and lists of common values ("often `main`, but can be `master` or `develop`"). When the value matters, replace the list with the command that finds it.

*Why it works:* such a sentence gives no instruction, and a literal model may read a list of examples as the complete set.

**Pattern N — Cut the recap.** Delete a sentence after a list, table or template that says again what it showed ("That is three sections: …", "These coexist; pick whichever fits"). When the recap holds a new rule, keep only the rule.

*Why it works:* the model has just read the list, so the recap adds words and no instruction.

**Pattern O — Cut the rule said again in negative form.** In "Stop and say so. Do not overwrite the file.", the second sentence repeats the first. Keep the form that names the action. Keep a negative only when it rules out a step that the positive form allows.

*Why it works:* two wordings invite the model to look for a difference between them. When the wordings differ slightly ("do not replace it without asking"), the model finds a difference that was never meant.

**Pattern P — Firm up or drop hedge words.** "usually", "typically", "often", "as needed" and "where possible" make a rule optional for a literal model. State the rule firmly. When the hedge marks a real exception, name that exception. Do not add a clause that lists every case. This is also the fix for an S grade lowered by a hedge.

*Why it works:* a firm rule is followed the same way every time, and naming one exception is shorter than listing every case.

**Pattern Q — Trim the frontmatter description.** A skill's `description` decides when the skill loads, and it is read in every session. Keep what the skill does in one sentence, its trigger phrases and its "NOT for" clauses. Cut any summary of the steps or the output.

*Why it works:* the description costs words in every session, and a model may follow a summary of the steps in place of the body, skipping its stop conditions.

The prose check in `references/grading-rubric.md` lists the text to keep even when it looks like K–Q. When unsure whether a cut changes behaviour, keep the sentence, or run the file on one fixed task before and after the cut and compare the results.
