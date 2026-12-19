# Engineering rules — process

Reference only. Not loaded into context; open it when auditing the loop.

```mermaid
sequenceDiagram
    autonumber
    actor H as You
    participant B as Build agent
    participant C as Chat agent
    participant A as AGENTS.md
    participant J as rules-journal.md

    Note over H,A: session start — harness injects A on every turn
    B->>A: loads R1–R9 (engineering work only)
    B->>H: R3 — "done" means `nix flake check`
    Note over B: work under R1 (ground) and R4 (smallest diff)

    alt you correct it
        H->>B: "that's wrong / you invented that"
    else it catches itself
        B->>B: R6 re-anchor, notices the drift
    end
    B->>J: R7 append one flush-left line, rule id or `new`
    B->>H: R2 — command line + exit status, then "done"

    opt casual conversation
        H->>C: question
        C->>H: answer, engineering rules not applied
        Note right of C: caught asserting something unverified
        C->>H: `journal: <line>` in the reply (edit denied)
        H->>J: paste if worth keeping
    end

    Note over H,J: periodic — review, not per-task
    H->>J: run the audit one-liner
    J-->>H: counts per rule, plus `new` gaps
    H->>B: "promote these"
    B->>H: R8 at most three candidate lines
    H->>A: approve → edit rule, mark line `→ Rn`
    H->>J: R9 prune unpromoted lines older than a quarter
```

## Verified

Dry run on a copy at `/tmp/opencode/journal-dryrun`; the real journal was not
written to.

| Check | Command | Result |
| --- | --- | --- |
| Rules are loaded | harness diff on save | applied live |
| Journal is not loaded | `grep -c instructions opencode.json` | `0` |
| Line format is parseable | `awk -F'\|' … '{print NF}'` | one value: `4` |
| Audit counts per rule | awk on 4 appended lines | `R2 1, R4 1, R7 1, new 1` |
| Promotion doesn't inflate counts | old line marked `→ R1` | stays `R1 1` |
| Pruning | drop unpromoted older than a quarter | stale `new` dropped, promoted kept |
| Real file is clean | same audit on the real journal | no output, 0 entries |

Two defects the dry run caught, both fixed in the journal header:

1. The audit originally used `rg`, which is not installed outside `nix develop`.
   Now `awk`, which is always present.
2. Example lines in the header were counted as real violations (`R2 2, R4 2` on
   a file with one each). Real entries are now flush-left; examples stay
   indented, and the audit reads only flush-left lines.

Not verified, by design: compliance. The rules are prose; the journal only
records evidence that they were broken. R9 removes rules that stop firing.
