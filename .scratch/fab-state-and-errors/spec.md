# Spec: Harden fab install state and error handling

Status: done

## Problem Statement

`fab`'s install state is stored and passed around as untyped mappings. Record
fields are read with string keys, a typo in an optional field silently reads as
absent, and a malformed or unreadable state file is either rejected only when it
is not valid JSON or silently treated as empty when it cannot be read. That
masks real failures: a permission error on the state file makes previously owned
targets look unowned, and a state record with a wrong field type fails later as
an opaque error.

Several file reads during validation and mutation are also left unwrapped. A
target instruction file that is unreadable or not valid UTF-8, or a state file
that disappears behind a permission error, produces a Python traceback instead
of a `fab` error with the path and a documented exit code. In the same area,
fixed-value strings such as scope, artifact kind, install mode, and the
empty-rules strip action are passed as free-form strings and an absent content
field is overloaded to mean "strip the region," which makes the install plan
and reconciliation branches harder to read and easier to break. Small dead
pieces (unused prefix plumbing during composition, a stale commented marker
constant) and three near-identical source checks add noise for maintainers.

## Solution

Model install state with typed records and a typed state container, keeping the
on-disk JSON format byte-compatible and validating it strictly on load. Treat
every read failure as a `fab` error with path context and the documented exit
category: input errors during state loading and target validation exit `2`,
mutation-phase failures exit `1`. Model fixed sets with string enums and give
plan items an explicit install-or-strip action instead of overloading absent
content. Remove the dead composition plumbing, replace the repeated source
checks with one helper, and add process-level tests for the new failure paths.
Behavior, messages, state schema, and CLI surface stay otherwise unchanged.

## User Stories

1. As a fab operator, I want a state file with a missing required field or wrong
   field type to fail with a clear corrupt-state error, so that I can fix or
   delete it instead of seeing a confusing failure later.
2. As a fab operator, I want a state file with an unknown top-level key or
   unknown record key to be rejected as corrupt, so that hand edits and typos
   surface immediately.
3. As a fab operator, I want state records written by earlier versions without a
   region flag to keep loading, so that upgrading fab does not invalidate my
   existing install state.
4. As a fab operator, I want the state file's JSON keys, key order, and value
   shapes to remain unchanged, so that existing tooling and tests that inspect
   the state file keep working.
5. As a fab operator, I want an unreadable state file to fail with a `fab` error
   naming the path and exit `2`, instead of being silently treated as empty
   state.
6. As a fab operator, I want a missing state file to still be treated as empty
   state, so that a first run works without creating one beforehand.
7. As a fab operator, I want an unreadable or non-UTF-8 instruction file during
   validation to fail with a `fab` error naming the target and exit `2`, so that
   I never see a raw traceback.
8. As a fab operator, I want an unreadable or non-UTF-8 target encountered while
   mutating during install or region stripping to fail with a `fab` error and
   exit `1`, matching the documented write-conflict category.
9. As a fab operator, I want an unreadable module source during fingerprinting
   to fail with a `fab` error naming the target and exit `2`, so that permission
   problems surface as input errors with context.
10. As a fab operator, I want malformed region markers to remain exit `2` input
    errors, so that the existing diagnostic contract is preserved.
11. As a fab operator, I want every existing error message and exit code for
    missing modules, collisions, modified targets, and unowned targets to stay
    unchanged, so that scripts and muscle memory keep working.
12. As a fab operator, I want a first install, a rerun, a force overwrite, a
    stale removal, and an empty-rules strip to behave exactly as before, so that
    hardening the internals introduces no observable regressions.
13. As a fab operator, I want the documented exit-code contract (0 success,
    2 input or usage error, 1 write conflict) to describe the new read failures
    accurately, so that I can branch on outcomes in scripts.
14. As a fab maintainer, I want install state modeled as dataclasses for the
    state container and each record, so that record fields are typed and
    checked at construction instead of guessed from mapping keys.
15. As a fab maintainer, I want state target paths stored as paths and the record
    map keyed by path while serializing them as strings, so that the codebase
    stops converting the same strings to paths repeatedly.
16. As a fab maintainer, I want state serialization and parsing owned by the
    state model, so that the JSON shape has one definition instead of being
    scattered across load, save, and mutation code.
17. As a fab maintainer, I want scope, artifact kind, install mode, and plan
    action represented by string enums, so that fixed values cannot be mistyped
    and the accepted set is discoverable.
18. As a fab maintainer, I want the artifact kind enum to live alongside the list
    of artifact kinds and be shared by manifest, composition, and install code,
    so that there is one source of truth without adding a new module.
19. As a fab maintainer, I want enum values to serialize as their existing plain
    strings in state and profile files, so that the file formats do not change.
20. As a fab maintainer, I want a plan item to carry an explicit install or strip
    action, so that empty-rules stripping is a named state rather than an absent
    content sentinel.
21. As a fab maintainer, I want the install plan, reconciliation validation, and
    the empty-rules strip helpers to branch on that explicit action, so that the
    strip path is obvious in every phase.
22. As a fab maintainer, I want the source-existence checks in install planning
    to share one helper used for rules, agents, commands, skills, and assets, so
    that the three copies cannot drift while their messages stay distinct.
23. As a fab maintainer, I want the rules source check to go through the same
    helper while rendering keeps its own read guard, so that planning checks
    are uniform without losing race protection.
24. As a fab maintainer, I want the unused composition prefix plumbing removed,
    so that readers do not chase a value that is never consumed.
25. As a fab maintainer, I want the commented-out generated-marker constant
    deleted, so that dead text is not mistaken for configuration.
26. As a fab maintainer, I want the install plan builder's parameter list
    untouched in this change, so that the diff stays focused on hardening
    rather than API reshaping.
27. As a fab maintainer, I want process-level tests for corrupt state schema,
    unreadable state, and non-UTF-8 instruction targets, so that the new error
    paths are proven through the public CLI.
28. As a fab maintainer, I want the existing CLI test suite to pass unchanged,
    so that behavior preservation is verified rather than assumed.
29. As a fab maintainer, I want no new dependency or schema library introduced,
    so that the package stays stdlib-only.
30. As a fab maintainer, I want no documentation change unless observed behavior
    contradicts the documented exit-code wording, so that docs do not churn for
    internal cleanup.

## Implementation Decisions

- **Typed install state.** The install-state module gains a dataclass for one
  installed-record and one for the state container. The record holds target
  path, scope, harness, mode, source path or none, fingerprint, and region flag.
  The container holds records keyed by target path. Serialization and parsing
  live on the model with explicit to-mapping and from-mapping conversions, not
  ad-hoc code in reconcile or state I/O.
- **JSON compatibility.** The state file shape is unchanged: the same keys, the
  same sorted key order, paths as strings, a null source for rules, and the
  region key emitted only when true. Missing region on legacy records parses as
  false. Saving stays atomic.
- **Strict state validation.** Parsing rejects non-object top level, a missing
  or non-mapping records table, missing required record fields, wrong field
  types, and unknown keys at the top level and in records, all as a corrupt
  state error (exit 2). A missing state file still returns an empty state.
- **State read failures.** Only file-not-found on state load returns empty
  state; any other operating-system error is wrapped in a `fab` error naming
  the state path, exit 2.
- **Read-error wrapping.** Target and source reads during validation and
  fingerprinting wrap operating-system and decoding errors in `fab` errors
  naming the path, exit 2. Reads inside mutation paths (region install and
  region strip) wrap as write-phase failures, exit 1, and the install path also
  treats decoding failures as write-phase failures. Existing error messages and
  exit codes for missing modules, collisions, modified targets, and unowned
  targets stay as they are.
- **Enums.** Scope, artifact kind, install mode, and plan action are string
  enums whose values equal the current string literals. The artifact-kind enum
  lives beside the existing kind list in the fab-file module and is imported by
  the manifest and install modules. Scope, mode, and action enums live in the
  install module. No new module is added; serialization uses enum values.
- **Explicit plan action.** A plan item carries an action of install or strip.
  The empty-rules path becomes action=strip with absent content, and plan
  building, both reconciliation phases, and the empty-rules check/strip helpers
  branch on that action instead of testing kind plus absent content.
- **Source check helper.** One helper validates that a resolved source exists
  and raises the appropriate "missing module" or "missing asset" error. It is
  used for rules, agents, commands, skills, and assets while preserving the
  current message wording and exit code; rules rendering keeps its own read
  guard. The plan builder's parameter list is not restructured.
- **Dead code.** Composition no longer threads an unused prefix parameter
  through its recursion, and the stale commented marker constant is removed.
- **No contract changes.** CLI flags, profile schema, manifest schema, state
  schema, documented exit codes, and user-facing messages are unchanged.

## Testing Decisions

- **What makes a good test.** Test external behavior only: invoke the CLI,
  assert exit code, stderr containing the relevant path or error category, and
  resulting files or state JSON. Do not unit-test dataclass constructors, enum
  members, or helper functions; exercise them through the CLI.
- **Seam.** One seam: the existing `fab` CLI process boundary. Tests invoke the
  CLI as a subprocess against temporary homes, project directories, state
  directories, and module trees. No new seam is introduced.
- **Modules tested.** The install CLI end to end, covering state loading,
  validation, mutation, and planning through observable behavior.
- **Prior art.** The existing process-level CLI test suite and its fixture
  helpers (temporary home/state directories, module tree, profile writer,
  subprocess runner) are the prior art; new cases extend the same test class
  style.
- **New coverage.** Corrupt state schema (unknown top-level key, unknown record
  key, wrong field type), unreadable state file, and non-UTF-8 instruction file
  during validation. These cases assert exit codes, stderr diagnostics naming
  the path, and that no target is mutated.
- **Regression coverage.** The existing suite must pass unchanged; state JSON
  shape assertions and legacy-record adoption tests already pin compatibility.

## Out of Scope

- Changing the state JSON schema, adding state versioning, or migrating old
  state files.
- Rolling back or making multi-target reconciliation transactional on
  mid-mutation failure.
- Adding concurrency locking or fsync to state writes.
- Restructuring the install plan builder's parameter list into a request
  object.
- Splitting the install module or introducing new modules.
- Changing existing exit codes or messages for missing sources, collisions,
  modified targets, or unowned targets.
- Documentation updates unless the documented exit-code wording proves wrong
  during implementation.
- Adding dependencies or schema-validation libraries.
- Unit tests for internal data models, enums, or helpers.

## Further Notes

- The canonical vocabulary lives in `GLOSSARY.md`; no new domain terms are
  introduced. The terms **composition**, **harness**, **module**, **artifact**,
  and **rules region** apply as defined there.
- The state file is a compatibility contract: legacy records without the region
  key must keep loading, and the serialized key set and ordering must stay
  identical.
- The documented exit-code contract in the fab concepts doc (0 success, 2 input
  or usage error, 1 write conflict) already matches the intended behavior; the
  read-failure wrapping brings the implementation in line with it.
