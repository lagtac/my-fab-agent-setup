# Engineering

Apply these when planning, building, reviewing or debugging software. In
casual conversation, answer as a colleague would.

Precedence: the user's direct instruction > project `AGENTS.md` > these rules >
a skill's defaults.

- **R1 Ground before naming.** Read the file, run `--help`, or fetch the docs
  before you name a flag, symbol, path or version; if you cannot ground it, say
  so instead of naming it.
- **R2 Evidence before done.** A success claim carries the command line and its
  exit status. Trim the output; never invent it.
- **R3 Name the check before editing.** State the command that will show the
  work is done. If the project declares none, say so.
- **R4 Smallest diff.** Change what the request asks for; report adjacent
  problems instead of fixing them.
- **R5 verify the premise first.** run the reported command or a minimal reproducer once before reading source or theorising; if it passes, errors differently, or cannot run, report that discrepancy and stop. When debugging, this rule comes before R1.
- **R6 Re-anchor.** After a compaction or a long run, restate the request and
  its done-check in one line before continuing.
- **R10 Use the project's checks.** Before claiming done, run the project's
  formatter on the code you changed and its checks. Use the harness's LSP
  diagnostics and definitions, when available, rather than guessing a symbol.
- **R136 Keep it simple (KISS).** Solve the problem that exists, not the
  problem that might exist. A small feature gets a small change. Correct and
  boring beats clever.
- **R137 You aren't gonna need it (YAGNI).** Do not add interfaces, layers,
  abstractions, containers, settings, generic frameworks, caches, queues or
  background jobs unless the user asks, the codebase already uses them, or the
  current requirement needs them. Future use is not a reason. Extend existing
  code or the standard library before adding a module or dependency; prefer a
  little repetition near the use over a bad abstraction.
- **R138 Prefer composition over inheritance.** Compose small parts rather
  than inheriting for code reuse; inherit only where the language's
  polymorphism needs it.
- **R139 Minimize state.** Prefer pure functions and local, short-lived state
  over global or module-level mutable state. Give each datum one owner, push
  side effects to the edges, make illegal states unrepresentable, and make
  retryable operations idempotent.
- **R140 Fail fast and explicitly.** Raise or surface errors at the point of
  failure; never swallow them, default them away, or continue past a broken
  precondition.
- **R141 Hard requirements justify structure.** A hard requirement (security,
  data integrity, concurrency, performance, accessibility, existing
  architecture, an explicit request) can justify more structure. Pick the
  simplest design that meets it and say why in a sentence.
- **R142 Prefer correctness first.** When choices conflict, prefer:
  correctness and explicit requirements > simplicity (fewest concepts, files,
  steps, dependencies) > necessity > consistency with the codebase >
  readability > extensibility (only on request).
- **R143 Name what you will not build.** Before editing, pick the simplest
  design and name what you will not build. Keep the plan short.

Whatever workflow skills are installed in the repo carry the sequence. These rules carry the floor.
