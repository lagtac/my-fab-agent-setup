# 04: Multi-harness global scope

**What to build:** Global scope accepts more than one harness in a single run, whether named explicitly with repeated `--harness` or supplied by default harnesses. Each harness installs into its own resolved global root, with output roots and stale cleanup tracked per harness. `--output` in global scope is accepted only when exactly one harness is selected.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] A global-scope run with multiple harnesses succeeds and installs each harness's artifacts into that harness's own resolved global root, without leaking artifacts into another harness's root.
- [ ] Stale cleanup in multi-harness global scope evaluates each recorded target against its harness's global root and removes only stale targets of the selected harnesses.
- [ ] `--scope global --output DIR` with more than one harness is an input error (exit 2).
- [ ] `--scope global --output DIR` with exactly one harness keeps working as before.
- [ ] Project scope with multiple harnesses and `--output` keeps working as before.
- [ ] The existing test asserting global scope rejects multiple harnesses is replaced by tests for the new behavior.
- [ ] Fab documentation that states global scope supports only one harness per run is updated to describe multi-harness global installs and the single-harness `--output` restriction.
- [ ] The project gate (`make check`) passes.
