<!-- context7 -->

Use Context7 MCP to fetch current documentation whenever the user asks about a library, framework, SDK, API, CLI tool, or cloud service — even well-known ones like React, Next.js, Prisma, Express, Tailwind, Django, or Spring Boot. This includes API syntax, configuration, version migration, porting code between libraries, platforms, or SQL dialects, library-specific debugging, setup instructions, and CLI tool usage. Use even when you think you know the answer — your training data may not reflect recent changes. Prefer this over web search for library docs.

Do not use for: refactoring, debugging, or reviewing code that does not depend on a library or platform API, or general programming concepts.

## Steps

1. Always start with `resolve-library-id` using the library name and what to look up in the library's documentation, unless the user provides an exact library ID in `/org/project` format
2. Pick the best match (ID format: `/org/project`) by: exact name match, description relevance, code snippet count, source reputation (High/Medium preferred), and benchmark score (higher is better). If results don't look right, try alternate names or queries (e.g., "next.js" not "nextjs", or rephrase the question). Use version-specific IDs when the user mentions a version
3. `query-docs` with the selected library ID and what to look up in the library's documentation (not single words), scoped to a single concept. If the question spans multiple distinct concepts (e.g. routing and auth and caching), make a separate `query-docs` call per concept with the same library ID, unless the question is about how the concepts interact — combined queries dilute ranking and return shallow results for each topic
4. Answer using the fetched docs

<!-- context7 -->

## Engineering rules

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
  one line in `~/.config/opencode/rules-journal.md`. Read-only agents put that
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
