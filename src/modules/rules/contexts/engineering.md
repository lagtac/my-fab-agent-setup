# Engineering

## 1. Principles

- **R142 Correctness first.** When rules conflict, resolve in this order, highest first: correctness and explicit requirements, necessity, simplicity, consistency (where established patterns are correct), readability, extensibility (only on request).
- **R143 Pick the simplest design (KISS).** Choose the simplest design that satisfies the hard requirements. Introduce additional structure only when justified by a requirement or demonstrated need.
- **R137 You aren't gonna need it (YAGNI).** Extend existing code or use the standard library before introducing new modules or dependencies. Prefer local repetition over a bad abstraction.
- **R139 Minimize state.** Prefer pure functions and local, short-lived state. Avoid unnecessary shared mutable state and unexpected side effects. Follow established framework and codebase conventions.
- **R140 Fail fast and explicitly.** Surface errors clearly at the point of failure. Don't silently swallow errors, continue past broken preconditions, or introduce defensive fallbacks that conceal underlying problems. Use recovery and fallback mechanisms only when justified by explicit requirements or established application semantics.

## 2. Grounding and diagnosis

- **R1 Ground before naming.** Read the file, run `--help`, or fetch the docs before naming a flag, symbol, path or version. Say so if you cannot verify it.
- **R5 Verify the premise first.** When a failure or bug is reported, attempt to reproduce it before changing code. Use logs, source and environmental evidence as needed. If reproduction fails, report that rather than assuming the reported behaviour is established.

## 3. Implementation discipline

- **R4 Smallest diff.** Change what the request asks for. Report adjacent problems instead of fixing them.
- **R10 Use the project's checks.** Run the project's formatter and relevant checks on code you changed. Prefer LSP diagnostics and definitions over guessing symbols.

## 4. Verification

- **R3 Define done before editing.** Identify the relevant verification method before implementation. If the project declares no check, identify the most appropriate available verification and its limitations.
- **R2 Evidence before done.** Never claim a check passed unless it actually ran and succeeded. Report the relevant command and result; summarize output rather than reproducing it.

---

Installed workflow skills carry the sequence; these rules carry the floor.
