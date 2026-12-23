# 01: Rule bench — toggle and verdict

**What to build:** A thin command-line bench that evaluates one rule at a time. Given a rule id, it emits two variant instruction files — one with the rule and one without it (or reworded) — and, given the evidence supplied (each variant's check exit code, rework, and token cost), it returns a keep-or-drop verdict. It fails loudly with a non-zero exit and a clear message when a rule id is missing or duplicated. The id syntax it parses is consistent with the existing engineering-rule convention and renders as clean, citable labels, not clutter.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Given a rule id, the bench deterministically emits both variant instruction files.
- [x] Given evidence where the candidate passes and the baseline does not, the bench returns keep; given no measurable effect and a token cost, it returns drop.
- [x] A missing or duplicated rule id exits non-zero with a clear message.
- [x] A process-level test invokes the bench against a temporary rule file and asserts on exit code and output.

## Comments

Resolved on integration branch `rules-eval`: `feat(rulebench)` (`b50e555`) plus the code-review fix `fix(rulebench)` (`3aafb25`). CLI is `python3 -m rulebench` with `toggle`/`reword`/`verdict` subcommands; process-level tests in `tests/test_rule_bench.py`.
