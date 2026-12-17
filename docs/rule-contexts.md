# Rule contexts

Context rules apply to one kind of project. They live as rule modules under `src/rules/contexts/`, and each context profile under `src/profiles/contexts/` selects its module. They do not load automatically. The build renders each context profile to `build/contexts/<name>.md`, and a project opts in by referencing that built file with the mechanism for its harness.

Pick the file that matches the project. Each module starts with the heading that describes what it covers.

- `build/contexts/coding.md`
- `build/contexts/coding-light.md`
- `build/contexts/research.md`
- `build/contexts/writing.md`

Use `coding.md` for applications and services, `coding-light.md` for small scripts and repo tooling. After editing a context rule module or its profile, run `python3 scripts/build_config.py` to regenerate `build/contexts/`.

## OpenCode

Add the context file to the project's `instructions` array in `opencode.json` or `.opencode/opencode.json`:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "instructions": ["~/projects/my-agent-skills/build/contexts/coding.md"]
}
```

`instructions` injects the file into the instruction stream, like `AGENTS.md`. A `references` entry only advertises a directory for the agent to read on demand, so it can miss rules that must always apply.

## Claude Code

Add an `@` import to the project's `CLAUDE.md` or `.claude/CLAUDE.md`:

```md
@~/projects/my-agent-skills/build/contexts/coding.md
```

The import expands at launch. An absolute `~` path keeps the reference stable across worktrees.

## More than one context

A project that spans two kinds, such as a coding project with a docs site, can list both. Put both paths in the same array:

```jsonc
"instructions": [
  "~/projects/my-agent-skills/build/contexts/coding.md",
  "~/projects/my-agent-skills/build/contexts/writing.md"
]
```
