# Verify platform behaviour the architecture depends on

Type: research
Status: open
Blocked by:

## Question

Which of the assumed OpenCode behaviours hold on the installed version? Resolve each check and record the exact result:

1. Does a global `skill` deny rule stop automatic skill loading in a plain session?
2. Can the developer load a hidden skill by its exact ID after `opencode/autoinvoke: "false"` is set? Does the skill load while the model's available-skills list omits it?
3. Does the installed platform honour `disable-model-invocation: true`? Does it honour `opencode/autoinvoke: "false"` and `opencode/slash: "true"`? Record which generation and mechanism works.
4. Do `edit` permission path patterns allow documentation-only edits for Plan? Do Plan's default edit denials get overridden by later allow rules?
5. Does a reviewer subagent run on its explicitly configured model, rather than inheriting the implementer's?
6. Which built-in subagents exist in the installed generation? Verify General, Explore, and whether a Scout agent is present.
7. After the global skill deny, does any installed plugin still steer the model toward skills?

Output: an answer per check, plus which config mechanism the new source configuration under `src/` must use.
