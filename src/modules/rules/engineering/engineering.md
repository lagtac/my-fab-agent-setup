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

For multi-step implementation, use the repo's workflow skills when installed
(`implement`, `tdd`, `diagnosing-bugs`, `code-review`): they carry the sequence,
these rules carry the floor.
