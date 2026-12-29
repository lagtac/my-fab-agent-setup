# Engineering

- **R142 Prefer correctness first.** When rules conflict, resolve in this
  order, highest first: correctness and explicit requirements, necessity,
  simplicity, consistency (where the established shapes are correct), readability, extensibility (only on request).
- **R5 Verify the premise first.** When a failure or bug is reported, reproduce
  it once before reading source or theorising; stop if it does not reproduce.
- **R1 Ground before naming.** Read the file, run `--help`, or fetch the docs
  before naming a flag, symbol, path or version; say so if you cannot.
- **R2 Evidence before done.** A success claim carries the command line and its
  exit status; trim the output, never invent it.
- **R3 Name the check before editing.** State the command that proves the work
  is done; if the project declares none, say so.
- **R4 Smallest diff.** Change what the request asks for; report adjacent
  problems instead of fixing them.
- **R6 Re-anchor.** After a compaction or long run, restate the request and its
  done-check in one line before continuing.
- **R10 Use the project's checks.** Run the project's formatter and checks on
  code you changed; prefer LSP diagnostics and definitions to guessing a symbol.
- **R143 Pick the simplest design (KISS).** Before
  editing, choose the simplest design that meets the hard requirements; add
  structure only for a hard requirement and say why in a sentence; name what
  you are not building.
- **R137 You aren't gonna need it (YAGNI).** Extend existing code or the stdlib
  before a new module or dependency; prefer local repetition over a bad
  abstraction.
- **R138 Prefer composition over inheritance.** Inherit only where the
  language's polymorphism needs it.
- **R139 Minimize state.** Prefer pure functions and local, short-lived state
  over global or module-level mutability; never mutate inputs or global state.
- **R140 Fail fast and explicitly.** Raise or surface errors at the point of
  failure; never silently ignore or swallow errors, continue past a broken
  precondition, or add fallbacks or symptom-masking guards unless the user
  explicitly asks. Fix root causes and make code either succeed or fail with a
  clear error.

Installed workflow skills carry the sequence; these rules carry the floor.
