# Platform, model provider, and skill collection are reversible defaults

**Status:** Proposed.

The platform (currently OpenCode), model provider (currently DeepSeek), and skill collection (currently a Pocock/Superpowers mix) are defaults whose values live in configuration, not architectural commitments. A platform or vendor swap rewrites only the files that implement the process: the adapter layer and per-choice configuration.

We chose this because each vendor changes policy, pricing, and features without notice, and a workflow should outlive any one of them.

**Considered options:** Commit to one platform or vendor for simplicity. Rejected: it turns a routine tool change into a rewrite of the workflow, and pins the process to vendor policies.
