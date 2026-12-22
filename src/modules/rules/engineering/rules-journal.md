# Rules journal

One line per failure event, written when it happens, by whoever noticed — agent
or human. Read only when promoting.

    <date> <scope> <rule|new> | <what happened> | <session id or file:line> | <proposed rule>

`scope` is `global` or the repo path. `<rule>` is the rule that was violated;
`new` means none covers it. Append `→ R<n>` when the line becomes a rule. Drop
unpromoted lines older than a quarter.

When reviewing, sort each line: `rule` means a rule existed and was missed; `new`
means none covered it. A one-off with no pattern is dropped, not promoted.

Real entries start in column 1; the examples below are indented so the audit
skips them. Count violations:

    awk -F'|' '/^20[0-9][0-9]-/ {n=split($1,a," "); print a[n]}' \
      ~/.config/opencode/rules-journal.md | sort | uniq -c | sort -rn

    2026-12-12 global R2 | claimed tests pass, never ran them | ses_abc / flake.nix | -
    2026-12-12 ~/src/api new | invented a `--json` flag on the CLI | ses_def / untracked | verify flags with --help first
    2026-12-12 ~/src/web R4 | reformatted an unrelated file in the diff | ses_ghi / src/app.ts:1 | -
