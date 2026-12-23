# The instruction file is co-owned by fab, skills, and the operator

**Status:** Proposed.

The instruction file (`AGENTS.md` for OpenCode, `CLAUDE.md` for Claude Code) is co-owned. fab owns the marker-delimited rules region (`<!-- fab:rules:start -->` … `<!-- fab:rules:end -->`) and regenerates only that block; skills own their heading-delimited sections; the operator owns everything else. We chose this so fab can compose its rules into a hand-authored file without clobbering operator prose or skill sections, and so a composition with no rules removes just fab's region and leaves the prose.

**Considered options:** Generate the whole instruction file and let fab own it in full. Rejected: it overwrites operator prose and skill sections on every run, and leaves no way to keep hand-authored orientation alongside composed rules.
