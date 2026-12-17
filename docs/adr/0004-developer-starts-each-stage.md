# The developer starts each workflow stage

**Status:** Proposed (invariant; validates during the first workflow phase).

The model does not choose the process or advance the workflow on its own. A stage ends when its gate is approved, and the developer starts the next stage by loading its stage skill. We chose this because a model that can chain stages on its own skips gates when the intermediate output looks good enough, and a prompt rule cannot reliably stop it.

**Considered options:** Let the model propose and advance the next stage when the gate appears satisfied. Rejected: prompt-only control is a request, not a control; the model cannot judge developer approval on the developer's behalf.
