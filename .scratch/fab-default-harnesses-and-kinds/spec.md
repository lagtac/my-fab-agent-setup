# Spec: Default harnesses and artifact-kind selection for `fab`

Status: ready-for-agent

## Problem Statement

An operator who targets the same harnesses on every run must repeat
`--harness opencode` (or `--harness claude`) on every invocation, and there is
no way to configure the usual harnesses once in a fab file. The key
`default_harnesses` is optional; leaving it unset is valid config, and a run
must then name `--harness` or fail with an input error. The canonical global
config has a commented-out `default_harnesses` line, but `fab` rejects any
`[config]` key other than `modules_prefix`, so enabling the key is an input
error.

Separately, an operator who wants to refresh only one kind of artifact — for
example rerun only skills after editing a skill, or only rules after editing a
rule module — has no way to say so. Every invocation composes and reconciles
every configured kind. Because stale cleanup treats the run's install plan as
the complete desired state, naively filtering the plan would also delete
previously installed artifacts of the other kinds, and state records do not
record which kind a target came from, so cleanup cannot tell them apart.

Global scope makes the first problem worse: it rejects more than one harness per
run because it computes a single output root, even though each harness resolves
its own global root. Configuring both harnesses as defaults would therefore
still require one manual invocation per harness.

## Solution

Add optional `[config] default_harnesses` to the fab-file schema, a list of
harness names used when `--harness` is absent. Leaving the key unset is valid.
An explicit `--harness` replaces the defaults entirely; when neither supplies a
harness, the run fails as an input error. The key is accepted in any layered
fab file and follows the existing merge rule: a later layer's list replaces an
earlier one, an absent key inherits, and `[]` clears it. The canonical global
config leaves the key unset (commented out); the repository's own project
`fab.toml` also leaves it unset.

Add boolean kind-selection flags to the `install` command: `--rules`,
`--agents`, `--commands`, `--skills`, `--assets`, and `--all`. Multiple specific
flags combine as a union; `--all` is mutually exclusive with them; omitting all
kind flags is equivalent to `--all`. A run synchronizes only the selected kinds
and leaves unselected kinds completely untouched — their installed files, state
records, and validation are not touched. Selected kinds are fully reconciled,
including stale-target removal within those kinds only. State records gain a
`kind` field so cleanup can filter by kind; legacy records without one are
skipped during partial selection and become eligible under full-kind selection
or when their target is reinstalled.

Lift the single-harness restriction on global scope so multiple harnesses —
explicit or defaults — install into their own resolved global roots in one run.
In global scope, `--output` remains valid only with exactly one harness.

## User Stories

1. As an operator, I want to set `default_harnesses` in my global config so
   that I do not repeat `--harness` on every fab run.
2. As an operator, I want `--harness` to replace configured defaults rather than
   append to them so that a one-off invocation targets exactly the harnesses I
   name.
3. As an operator, I want a missing harness selection to fail with an input
   error when neither `--harness` nor `default_harnesses` supplies one, so that
   I never get a silent no-op.
4. As an operator, I want a project fab file to override inherited
   `default_harnesses`, so that one project can target a different set of
   harnesses than the global default.
5. As an operator, I want an absent `default_harnesses` to inherit from an
   earlier layer, and an empty list to clear it, matching how every other list
   key merges.
6. As an operator, I want a malformed `default_harnesses` value (wrong type or
   non-string entries) rejected with a clear input error naming the file, so
   that config mistakes fail fast.
7. As an operator, I want an unknown harness in `default_harnesses` to fail with
   the existing unknown-harness error so that typos are caught.
8. As an operator, I want to select only rules with `--rules` so that I can
   refresh the instruction file's rules region without touching agents,
   commands, skills, or assets.
9. As an operator, I want to select only skills with `--skills` so that I can
   install or refresh skills quickly.
10. As an operator, I want `--agents`, `--commands`, and `--assets` to select
    their respective kinds so that each artifact kind can be synchronized
    independently.
11. As an operator, I want to combine multiple kind flags such as
    `--rules --skills` so that one run synchronizes the union of the kinds I
    selected.
12. As an operator, I want a run with no kind flag to behave exactly as today
    (all kinds) so that existing invocations are unchanged.
13. As an operator, I want `--all` combined with a specific kind flag rejected
    as a usage error so that contradictory selection intent is caught.
14. As an operator, I want unselected kinds left completely untouched during a
    partial run so that refreshing skills never removes or rewrites rules,
    agents, commands, or assets I installed earlier.
15. As an operator, I want unselected kinds not validated during a partial run
    so that a broken module in another kind does not block a targeted refresh.
16. As an operator, I want stale targets of a selected kind removed as usual so
    that deselecting a skill while running `--skills` still cleans up its
    installed copy.
17. As an operator, I want existing rules-region behavior preserved when rules
    are selected, including replacing the region and stripping it when the
    resolved rules list is empty, so that co-owned instruction files keep
    working.
18. As an operator, I want selected assets installed only for the selected
    harnesses so that partial asset runs match the chosen harness set.
19. As an operator, I want install state to record each target's artifact kind
    so that kind-aware cleanup can distinguish targets after the fact.
20. As an operator upgrading fab with existing install state, I want legacy
    records without a recorded kind not removed during partial runs so that an
    upgrade followed by a targeted refresh cannot delete unrelated artifacts.
21. As an operator upgrading fab, I want legacy records still cleaned up under a
    full selection, and rewritten with a kind when their target is reinstalled,
    so that state converges without manual migration.
22. As an operator, I want `--scope global` to accept multiple harnesses in one
    run, installing each into that harness's own global root, so that configured
    defaults work for global installs too.
23. As an operator, I want `--scope global --output DIR` with more than one
    harness rejected as an input error so that an ambiguous single destination
    is never guessed.
24. As an operator, I want `--scope global --output DIR` with exactly one
    harness to keep working as today so that explicit output overrides remain
    available.
25. As an operator, I want project scope with multiple harnesses and `--output`
    to keep working as today so that existing multi-harness project installs are
    unchanged.
26. As an operator, I want `default_harnesses` to be optional so that a fab
    file without it is valid, and I want the docs to state clearly that the run
    fails only when neither `default_harnesses` nor `--harness` selects a
    harness.
27. As an operator reading the docs, I want the fab schema, concepts,
    getting-started, architecture, and README pages to explain
    `default_harnesses`, kind selection, partial reconciliation, and
    multi-harness global scope so that the documented workflow matches the CLI.
28. As a maintainer, I want the glossary to name the new concepts (kind
    selection and default harnesses) without implementation detail so that
    future docs and specs use shared vocabulary.
29. As a maintainer, I want the existing test that asserts global scope rejects
    multiple harnesses replaced with tests for the new behavior so that the
    suite reflects the contract.

## Implementation Decisions

- **Schema.** `[config]` gains optional `default_harnesses`, a list of strings.
  It is allowed only under `[config]`; unknown keys remain input errors. The
  key may be omitted; a fab file without it is valid config. Parsing validates
  that a present key is a list whose entries are all strings, mirroring the
  existing list-key validation.
- **Config layering.** `default_harnesses` is carried on the parsed fab file and
  merged override-by-key with the other list keys: a later layer's present list
  replaces the earlier one, an absent key inherits, and `default_harnesses = []`
  clears an inherited value. An absent key is valid in any layer; when no layer
  supplies one, the effective value stays unset and that is valid config. It
  participates in the same config discovery and `--config` / positional
  `PROFILE` layering as `modules_prefix`. A referenced profile (through
  `profiles`) is a composition input, not a config layer; its `[config]` is not
  merged into the effective layers, consistent with existing config handling.
- **Harness resolution.** When `--harness` is absent, the effective
  `default_harnesses` supplies the harness list. An explicit `--harness`
  replaces defaults entirely (no append). A missing or empty effective
  `default_harnesses` is valid config; the input error (exit 2) occurs only at
  harness resolution when `--harness` is also absent. Harness names are
  validated by loading their adapter manifests, as today, so an unknown name
  fails with the existing unknown-harness error.
- **CLI surface.** The `install` command accepts `--rules`, `--agents`,
  `--commands`, `--skills`, `--assets`, and `--all` as boolean flags.
  `--profiles` is not added: a profile is a fab file used for composition, not
  an artifact kind with an install destination. Flags are accepted in the
  parser's normal positions, including after the `install` command.
- **Kind selection.** Specific flags combine as a union. `--all` is mutually
  exclusive with any specific kind flag and is a usage error (exit 2) when
  combined. No kind flag selects every kind, identical to `--all`. Selection
  determines which kinds enter plan construction, so unselected kinds are
  neither validated nor installed nor considered stale.
- **Plan and reconciliation.** Only selected kinds are built into the install
  plan and reconciled. For selected kinds, reconciliation is unchanged: install
  or update targets, detect collisions among selected targets, and remove stale
  owned targets of those kinds. Rules keep existing region behavior, including
  the empty-resolved-rules strip path. Assets are processed only for selected
  harnesses. Unselected kinds' targets and state records remain untouched.
- **State schema.** The install state is now modeled with strict typed records,
  and unknown record keys are rejected as corrupt state. Each record gains an
  optional `kind` field whose value is the existing artifact-kind vocabulary
  (`rules`, `agents`, `commands`, `skills`, or `assets`), reusing the typed
  artifact-kind model rather than raw strings. The top-level shape (a JSON
  object with a `records` map keyed by target path) is unchanged, but the record
  schema is extended: older fab versions treat the new `kind` key as corrupt
  state, so downgrading after new records are written is not supported. The new
  version still parses legacy records without `kind`.
- **Legacy state.** State records written before this feature lack `kind`.
  Missing `kind` parses as a legacy/unknown kind and is excluded from
  stale-removal checks during partial selection. Under a selection covering
  every kind (including `--all`), legacy records are eligible for stale cleanup
  as before. When a legacy target is reinstalled or updated by any run, its
  record gains the appropriate `kind`. A record with a present but invalid
  `kind` value fails strict state validation as corrupt state; unknown record
  keys other than `kind` remain rejected.
- **Global scope.** Multiple harnesses are allowed in global scope. Each
  harness resolves its own global root from its manifest; output roots and stale
  cleanup are tracked per harness. `--output` in global scope is allowed only
  when exactly one harness is selected; with more than one it is an input error.
  Project scope behavior is unchanged, including shared output root for multiple
  harnesses.
- **Canonical config.** The canonical global config leaves `default_harnesses`
  unset (the line stays commented out), and the repository's project `fab.toml`
  also does not declare it. Both remain valid configs, and runs need
  `--harness` unless a layer supplies defaults.
- **Documentation.** Update the fab schema, concepts, getting-started,
  architecture, and README to document `default_harnesses`, the kind flags,
  partial-selection reconciliation, and multi-harness global scope. The docs
  must state clearly that `default_harnesses` is optional, that a missing key is
  valid config, and that a run fails with an input error only when neither
  `--harness` nor `default_harnesses` selects a harness. Add short,
  implementation-free glossary entries for kind selection and default harnesses.

## Testing Decisions

- **Seam.** One seam: the process-level `fab` CLI boundary in
  `tests/test_fab.py`. Tests invoke `python3 -m fab` against temporary module
  trees, homes, state directories, and project directories, and assert on exit
  code, stderr, output files, and state file contents. Tests do not import `fab`
  internals and no new seams are introduced.
- **What makes a good test.** Assert external behavior only: the command-line
  contract, exit codes and errors, the files fab writes/updates/removes, and the
  persisted state records. Do not assert internal helper behavior or exact
  internal data structures beyond the documented state-record contract.
- **Prior art.** `tests/test_fab.py` already uses this seam and its fixture
  helpers for config discovery, layering, harness selection, install, and
  reconciliation tests; new tests extend that file in the same style.
- **Coverage.**
  - `default_harnesses`: used when `--harness` is absent; explicit `--harness`
    overrides and does not append; missing key in a config is valid and works
    with `--harness`; missing key with no `--harness` is an input error; missing
    both is an input error; project layer overrides global; absent layer
    inherits; empty list clears; wrong type and non-string entries rejected;
    unknown harness name fails; canonical config with the key unset remains
    valid.
  - Kind flags: each specific flag installs and reconciles only its kind; no
    flag equals `--all`; multiple specific flags union; `--all` with a specific
    flag is a usage error; unselected kinds' installed files and state records
    are untouched and their invalid modules are not validated; stale targets of
    selected kinds are removed; empty rules with rules selected still strips the
    region; selected assets only apply to selected harnesses.
  - State: new records include `kind`; the existing state key-shape test is
    updated for the added field; a present invalid `kind` is rejected as corrupt
    state; legacy records without `kind` load and survive partial runs; legacy
    stale targets are removed under `--all`; reinstalling a legacy target
    records its kind.
  - Global scope: multiple harnesses install into their separate global roots
    in one run; `--output` with multiple harnesses is an input error; `--output`
    with one harness still works; project scope multi-harness and `--output`
    behavior unchanged.
  - The existing test asserting global scope rejects multiple harnesses is
    replaced by tests for the new multi-harness global behavior.

## Out of Scope

- A `--profiles` install kind or installing fab profile files into harness
  layouts.
- Merging `default_harnesses` arrays across layers, or appending `--harness` to
  `default_harnesses`.
- Inferring a missing `kind` on legacy state records from target paths.
- An uninstall command or kind-specific uninstall surface.
- Enabling the canonical global config's commented-out `default_harnesses` line,
  or changing its default harness set to include Claude.
- Per-kind scope or output overrides, or changing project-scope propagation.
- Changes to module corpora, profile content, harness manifests, or layouts.
- Migrating or rewriting existing installed artifacts beyond the normal
  reconciliation of selected kinds.
- Backward compatibility for an older fab reading state written after records
  gain `kind`; its strict parser rejects the unknown record key.

## Further Notes

- The canonical global config's `default_harnesses` line is commented out
  because the parser rejects the key today. This feature makes the key valid
  without enabling it, so the canonical config still requires `--harness`.
- Existing documentation that states global scope is limited to one harness per
  run must be updated alongside the behavior change.
- The implementation should be verified with the project gate (`make check`,
  which runs lint, typecheck, and tests) and the docs/glossary updates.
