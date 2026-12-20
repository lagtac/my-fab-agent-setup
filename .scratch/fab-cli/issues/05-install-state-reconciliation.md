# 05: Install state, reconciliation, and safety

**What to build:** Install-state records, idempotent reruns, mode switching, stale cleanup, and safety refusals.

**Blocked by:** 03 — Profile references and recursive composition; 04 — Project vs global scope, output, global roots, single/multi harness

**Status:** ready-for-agent

- [ ] Installed targets are recorded under XDG state keyed by resolved absolute output path, scope, and harness, with mode, source, and fingerprint.
- [ ] Reruns are idempotent; owned targets matching their fingerprint are updated, and switching modes replaces an owned target safely.
- [ ] Stale owned targets no longer selected are removed, including a generated instruction file when rules become empty.
- [ ] A modified owned target or an unowned path at a selected destination aborts the whole run before changing anything.
- [ ] `--force` overrides those refusals while whole-plan validation still runs before mutation.
- [ ] No partial writes: a failed run leaves the destination unchanged.
