# The reviewer runs on a different provider than the implementer

**Status:** Proposed (invariant; validates during the first workflow phase).

The review agent receives the spec and the diff, never the implementer's chat, and runs on a different model provider than the implementing agent. We chose this because a second pass on the same model tends to share the first model's blind spots; a different provider gives a genuinely independent check.

**Considered options:** Review with the same model in a fresh context. Rejected: fresh context removes conversational bias, not the model's systematic errors. Keep the implementer's chat in the review context. Rejected: it anchors the reviewer to the implementer's reasoning and justification.
