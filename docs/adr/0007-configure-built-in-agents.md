# Configure built-in agents instead of replacing them

**Status:** Proposed. Promote after the platform audit confirms the installed generation's built-in agents.

OpenCode ships two primary agents and built-in subagents. This architecture configures those built-ins rather than creating parallel custom agents, and creates only one new agent: the reviewer. An earlier draft's custom agent model overlapped with the built-ins and would need maintenance as the platform changes.

**Considered options:** Define a full set of custom agents with their own prompts and permissions. Rejected: duplicates platform-maintained defaults, creates drift when built-ins change, and adds maintenance for no capability gain.
