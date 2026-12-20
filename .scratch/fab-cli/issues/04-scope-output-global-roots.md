# 04: Project vs global scope, output, global roots, single/multi harness

**What to build:** Explicit `--scope` (project default, or global), `--output` defaults (`.` for project, the harness's first resolvable global root for global), and multi-harness project runs versus single-harness global runs.

**Blocked by:** 02 — All artifact kinds, both harnesses, and link mode

**Status:** ready-for-agent

- [ ] `--scope project` (default) and `--scope global` are explicit; scope is never inferred from the output path.
- [ ] `--output` defaults to `.` for project scope and to the manifest's first resolvable global root for global scope.
- [ ] Global scope accepts exactly one harness per invocation; project scope accepts multiple harnesses in one run.
- [ ] A global root resolves through the manifest's `global_roots` list in order.
