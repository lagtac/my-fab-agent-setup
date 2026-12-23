# The instruction file is co-owned by fab, skills, and the operator

**Status:** Proposed.

The instruction file is co-owned. The file is `AGENTS.md` for OpenCode and `CLAUDE.md` for Claude Code. fab owns the marker-delimited rules region and regenerates only that block. Skills own their heading-delimited sections. The operator owns everything else. We chose this so fab can compose its rules without clobbering hand-authored prose. A composition with no rules removes only fab's region and leaves the prose.

**Considered options:** Generate the whole instruction file and let fab own it in full. Rejected: it overwrites operator prose and skill sections on every run, and leaves no way to keep hand-authored orientation alongside composed rules.
