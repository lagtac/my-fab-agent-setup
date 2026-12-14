# What a solo dev's agentic setup needs beyond global rules and skills

Rules and skills are the *content* layer. The rest of a modern setup is the
plumbing that makes that content repeatable, safe, and verifiable.

## 1. Deterministic workflows (commands)

Skills are invoked by judgement; commands are invoked by muscle memory.
Encode the flows you actually repeat:

- new feature → plan → implement → test → review
- fix failing CI
- bump dependencies

`global/global1/commands/` is the place. The bar is whether they encode your
real sequence, not generic prompts.

## 2. Subagents with scoped context and permissions

One mega-agent burns context and mixes concerns. Typical split:

- explorer — read-only search/read
- implementer — write access
- reviewer — read-only, fresh context (no self-approval bias)

Reviewer-as-different-context is the highest-leverage piece for solo work,
because there is no second human.

## 3. Guardrails: permissions, hooks, sandboxing

Rules are advisory; permissions are enforced.

- per-tool allow/deny (`git push`, `rm -rf`, installs, network)
- pre-write hooks running formatters/linters
- git worktrees so agents cannot damage the main working tree
- deny-by-default on secret paths (`.env`, credential files)

## 4. MCP servers / external context

Docs (Context7), issue tracker, database schema, browser automation,
error tracking. Pick the two or three actually used — every MCP server is
context tax.

## 5. A verification loop

The main differentiator. Tests, typecheck, lint, and build behind one command
the agent can run and read, plus config tests:

- `tests/` — assertions that config renders correctly
- `scripts/skills_audit.py` — skill frontmatter and inventory
- assertions that symlinks resolve per harness

## 6. Reproducibility and drift control

`skills-lock.json` is the right instinct. Extend it to MCP versions,
model/provider pins, and a CI job that fails on uncommitted generated config.
Without this a config repo rots silently.

## 7. Memory and decisions

`GLOSSARY.md`, `docs/adr/`, `.scratch/<feature>/` issue files. Storage is
usually solved; the gap is retrieval — the agent must be told to check them.

## 8. Harness adapters, not harness configs

Keep every capability in `global/`, let `harnesses/<harness>/` translate.
The failure mode is capability drift where one harness silently lacks a
skill, command, or agent.

## 9. Cost and observability

Token spend visibility, retention of agent session logs, and knowing which
skills and commands are actually used. Otherwise dead skills keep costing
context.

## 10. Secrets hygiene

Agents reading `.env`, credentials in MCP config, and keys leaking into logs.
Enforced by permission rules, not by prose.

## Priority for one person

1. verification loop
2. subagent reviewer
3. enforced permissions and worktrees
4. commands
5. MCP servers
6. everything else

Rules and skills multiply whatever the verification loop can prove.
