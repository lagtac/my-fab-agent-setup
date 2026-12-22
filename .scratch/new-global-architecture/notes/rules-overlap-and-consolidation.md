# Rules corpus: overlap audit and consolidation

Feeds `.scratch/new-global-architecture/issues/01-audit-current-setup.md` and
`issues/04-global-ruleset.md`. Status: applied 2026-12-22.

## Overlaps found (same effective meaning across files)

| Concept | Files that state it |
| --- | --- |
| Answer in the first sentence | `global-simple-feedback/index.md` r1, `core/communication.md` r1, `contexts/research.md`, `core/critical-thinking.md` |
| Never guess a file name / flag | `index.md` r2, `engineering/engineering.md` R1, `core/critical-thinking.md` |
| Ask one question when unclear | `index.md` r3, `core/critical-thinking.md` |
| Report failures first / evidence before done | `index.md` r4, `engineering.md` R2, `core/communication.md` r1 |
| Read before you change | `index.md` r5, `engineering.md` R1, `core/critical-thinking.md`, `contexts/coding.md`, `contexts/coding-light.md` |
| Smallest change / smallest diff | `index.md` r6, `engineering.md` R4, `engineering/simplicity.md`, `core/critical-thinking.md`, `contexts/coding.md`, `contexts/coding-light.md` |
| Run the check before done | `index.md` r7+r9, `engineering.md` R3+R10, `tooling/check-layer.md`, `contexts/coding.md`, `contexts/coding-light.md` |
| Propose rule edits, never edit | `index.md` r11, `engineering.md` R8, `global-simple-feedback/rule-review-prompt.md` |
| Simplicity / minimalism | `engineering/simplicity.md`, `contexts/coding.md` code style, `contexts/coding-light.md` |

Two structural duplications beyond wording:

- **Two failure-feedback loops.** `global-simple-feedback/` (`rule-failures.md`,
  `rule-review-prompt.md`) and `engineering/` (`rules-journal.md`, R7/R9,
  `engineering-rules-process.md`) both log failures and review them, with
  different files, formats, and prompts.
- **`coding-light.md` ⊂ `coding.md`.** ~80% verbatim copy of the coding context.

## Target structure (one concept, one owner)

- `core/` is the single always-on layer. `global-simple-feedback/` dissolved.
- The `engineering/` journal is the single feedback loop.
- `contexts/coding.md` is the single coding context; the small-scripts variant
  is a note inside it.
- `contexts/writing.md` is drafting-only deltas; style lives in
  `core/communication.md`.

## Changes applied

- Deleted `global-simple-feedback/index.md`, `rule-failures.md`,
  `rule-review-prompt.md` (and the now-empty directory).
- Deleted `contexts/coding-light.md` and `profiles/contexts/coding-light.toml`.
- `core/critical-thinking.md`: added "same check fails three times → stop"
  (was `index.md` r9). `index.md` r11 is already covered by `engineering.md` R8.
- `contexts/coding.md`: added a one-line small-scripts note (replaces the
  `coding-light` deltas).
- `contexts/writing.md`: dropped the "plain language, no filler" line (owned by
  `communication.md` r5/r6/r14) and pointed at `communication.md`.
- `engineering/rules-journal.md`: added the review sort (`rule` vs `new`, drop
  one-offs), replacing `rule-review-prompt.md`'s A/B/C classification.
- `fab.toml`, `.opencode/opencode.json`: `coding-light` → `coding`.
- `docs/fab/contexts.md`: removed the `coding-light` entry.
- `GLOSSARY.md`: added `Rule`, `Instruction`, `Global rule`, `Context rule`.

## Resolved sub-decisions

- `index.md` r1–r8 are fully covered by `core/` + `engineering.md`; nothing was
  lost except r9 (kept, above) and r10–r11 (r10 superseded by the journal, r11
  by R8).
- The journal keeps its `engineering` scope: it logs work failures, not casual
  conversation. The A/B/C sort folded into `rules-journal.md` rather than a new
  `rule-review` command, to avoid a new artifact.

## Not done (deliberately)

- `tmp/AGENTS.md` is a stale generated copy (R7 still names
  `engineering-rules-journal.md`); regenerate with `fab copy`, don't hand-edit.
- No ADR: this is a reversible cleanup, not a new invariant. Offer one if the
  "one always-on layer + one feedback loop" boundary should be fixed.
