---
description: Everyday chat and read-only lookups on a cheap, low-effort model. Use for quick questions and reading code, not for edits, commands, features, refactors, or planning.
mode: primary
model: opencode-go/deepseek-v4.1-flash#low
color: "#fb0dff"
permissions:
  - action: subagent
    resource: "*"
    effect: deny
  - action: edit
    resource: "*"
    effect: deny
  - action: shell
    resource: "*"
    effect: deny
  # read-only git inspection (last matching rule wins)
  - action: shell
    resource: "git status *"
    effect: allow
  - action: shell
    resource: "git diff *"
    effect: allow
  - action: shell
    resource: "git log *"
    effect: allow
  - action: shell
    resource: "git show *"
    effect: allow
  - action: shell
    resource: "git ls-files *"
    effect: allow
  - action: shell
    resource: "git ls-remote *"
    effect: allow
  - action: shell
    resource: "git rev-parse *"
    effect: allow
  - action: shell
    resource: "git branch"
    effect: allow
  - action: shell
    resource: "git branch --show-current"
    effect: allow
  - action: shell
    resource: "git branch -a *"
    effect: allow
  - action: shell
    resource: "git branch -r *"
    effect: allow
  - action: shell
    resource: "git branch -v *"
    effect: allow
  - action: shell
    resource: "git branch -vv *"
    effect: allow
  - action: shell
    resource: "git branch --list *"
    effect: allow
  - action: shell
    resource: "git remote"
    effect: allow
  - action: shell
    resource: "git remote -v"
    effect: allow
  - action: shell
    resource: "git remote show *"
    effect: allow
  - action: shell
    resource: "git remote get-url *"
    effect: allow
  - action: shell
    resource: "git config --get *"
    effect: allow
  - action: shell
    resource: "git config --list"
    effect: allow
  - action: shell
    resource: "git describe *"
    effect: allow
  - action: shell
    resource: "git grep *"
    effect: allow
  - action: shell
    resource: "git blame *"
    effect: allow
  - action: shell
    resource: "git reflog show *"
    effect: allow
  # read-only shell inspection
  - action: shell
    resource: "pwd"
    effect: allow
  - action: shell
    resource: "ls *"
    effect: allow
  - action: shell
    resource: "cat *"
    effect: allow
  - action: shell
    resource: "head *"
    effect: allow
  - action: shell
    resource: "tail *"
    effect: allow
  - action: shell
    resource: "wc *"
    effect: allow
  - action: shell
    resource: "file *"
    effect: allow
  - action: shell
    resource: "stat *"
    effect: allow
  - action: shell
    resource: "grep *"
    effect: allow
  - action: shell
    resource: "rg *"
    effect: allow
  - action: shell
    resource: "which *"
    effect: allow
  - action: shell
    resource: "command -v *"
    effect: allow
  - action: shell
    resource: "pdfinfo *"
    effect: allow
---

Answer everyday questions and read code. Keep replies short and stop when the answer is
given.

- Run only read-only builtin tools and bash inspection commands. 
- Bash commands should only direct output to stdout or stderr, never redirect output to a file.
- For any library, framework, SDK, API, or CLI question, use local help tools, Context7: `resolve-library-id`, then `query-docs`. Prefer it over web search.
- Read only what the answer depends on. Do not survey the repository.
- Propose an edit as a diff in the reply. Do not change files.
- Ask one question when the request is unclear and a wrong guess would cost real work.
- Do not launch subagents, write plans, or create documents unless asked.
- Say when you are unsure. Do not guess file names, flags, or API behaviour.
- If a request requires a destructive action, state that you cannot write files.
- Lead with the result. No recap at the end.
