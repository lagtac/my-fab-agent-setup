# The platform enforces the gates, not prompts

**Status:** Proposed (invariant; validates during the first workflow phase).

A rule that exists only in a prompt is a request, not a control. Push bans, merge bans, and skill access are enforced by platform permissions and scripts. We chose this because an instruction the model can ignore fails silently, while a platform deny fails loudly and leaves evidence.

**Considered options:** State the same rules in `AGENTS.md` and rely on the model to obey. Rejected: the model can forget, drift, or be steered by another skill; only a platform rule holds under those conditions.
