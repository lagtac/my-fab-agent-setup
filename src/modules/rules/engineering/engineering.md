# Engineering

Apply these when planning, building, reviewing or debugging software. In
casual conversation, answer as a colleague would.

Precedence: the user's direct instruction > project `AGENTS.md` > these rules >
a skill's defaults.

- **R1 Ground before naming.** Read the file, run `--help`, or fetch the docs
  before you name a flag, symbol, path or version.
- **R2 Evidence before done.** A success claim carries the command line and its
  exit status. Trim the output; never invent it.
- **R3 Name the check before editing.** State the command that will show the
  work is done. If the project declares none, say so.
- **R4 Smallest diff.** Change what the request asks for; report adjacent
  problems instead of fixing them.
- **R5 Disagree with evidence first.** When the premise is wrong, say so before
  doing the work.
- **R6 Re-anchor.** After a compaction or a long run, restate the request and
  its done-check in one line before continuing.
- **R7 Capture at the event.** A correction, or a moment you catch yourself, is
  one line in `~/.config/opencode/engineering-rules-journal.md`. Read-only agents put that
  line in the reply, prefixed `journal:`.
- **R8 Propose, never edit.** Rule changes arrive as at most three lines, each
  naming the failure it prevents, during a review or when asked — never
  mid-task. This covers project `AGENTS.md` too.
- **R9 Earn the line.** A rule stays only while it changes behaviour and names a
  failure it prevented; dead rules get deleted. Keep this section under 50 lines
  and 15 rules.

For multi-step implementation, use the repo's workflow skills when installed
(`implement`, `tdd`, `diagnosing-bugs`, `code-review`): they carry the sequence,
these rules carry the floor.
