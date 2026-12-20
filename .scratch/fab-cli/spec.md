# Spec: `fab` as the single composition/install CLI

Status: ready-for-agent

## Problem Statement

Maintaining this agent configuration currently means running two scripts in
sequence — `scripts/build_config.py` to compose generated instruction files into
`build/`, then `scripts/link_config.py` to symlink a subset of them into harness
roots — and those scripts only handle the composed instruction files, not
agents, commands, skills, or harness assets. The selection itself is spread
across an old `[profile.*]`-wrapped TOML schema and per-harness `links.json`
manifests that the link script ignores. A user who wants one coherent install of
their chosen rules, agents, commands, skills, and harness config across OpenCode
and Claude Code has to hand-manage several pieces of tooling and two separate
files.

## Solution

Provide a single `fab` CLI that composes user-selected agent artifacts from a
profile into harness-compatible output, using one source of truth shared across
harnesses. A fab file works either as a configuration layer or as a composable
profile; a project can copy a profile as its `fab.toml` or reference profiles
from a shared profile collection. `fab` reads the resolved configuration,
validates every input, builds a complete install plan, then installs (`link` or
`copy`) the selected artifacts into the chosen harnesses' layouts, reconciling
against recorded install state on reruns so owned files are updated or removed
and unowned or modified files are never silently overwritten.

## User Stories

1. As an agent-config operator, I want a single `fab` command that both composes
   and installs my selected artifacts, so that I do not juggle a separate build
   script and a separate link script.
2. As an operator, I want to declare my artifact selection in a flat TOML or
   JSON fab file, so that profiles are simple key/value lists rather than nested
   `[profile.*]` wrappers.
3. As an operator, I want selected rule modules composed into one harness
   instruction file, so that all my rules load in a single file per harness.
4. As an operator, I want to choose which harnesses to target with `--harness`,
   so that I only install into the runtimes I actually use.
5. As an operator, I want both `link` and `copy` install modes, so that I can
   choose between live symlinks to my modules and a copied snapshot.
6. As an operator, I want project scope to be the default, so that running `fab`
   inside a project installs into that project's own layout.
7. As an operator, I want an explicit `--scope` option, so that scope is never
   inferred from the output path.
8. As an operator, I want global and project config discovery layered together,
   so that a project inherits shared config unless it overrides it.
9. As an operator, I want to reference other profiles from a profile, so that I
   can compose reusable context profiles.
10. As an operator, I want to reference profiles from a shared collection by an
    absolute or `~` path, so that I do not have to copy profiles into every
    project.
11. As an operator, I want to copy a single profile file as my project's
    `fab.toml`, so that a project can own a self-contained profile.
12. As an operator, I want an empty list in a later layer to clear an inherited
    selection, so that I can opt out of inherited rules or skills.
13. As an operator, I want repeated artifact sources deduplicated per kind, so
    that a module referenced more than once installs only once.
14. As an operator, I want cycles in profile references to fail with the
    reference chain shown, so that I can fix a misconfigured reference.
15. As an operator, I want the generated instruction file marked as generated,
    so that I know not to hand-edit it.
16. As an operator, I want install state recorded per installed target, so that
    reruns know what `fab` owns.
17. As an operator, I want stale owned targets no longer selected to be removed,
    so that deselected artifacts do not linger in the harness layout.
18. As an operator, I want `fab` to refuse to overwrite a file I modified since
    it was installed, so that my edits are safe.
19. As an operator, I want a `--force` flag that overrides those refusals, so
    that I can intentionally overwrite or remove a conflicting target.
20. As an operator, I want the whole install plan validated before any disk
    mutation, so that a failed run leaves the destination unchanged.
21. As an operator, I want collision detection, so that two different sources
    targeting the same destination abort with a report before writing.
22. As an operator, I want predictable exit codes distinguishing success, input
    error, and write conflict, so that scripts can branch on the outcome.
23. As an operator, I want `--config FILE` to bypass discovery, so that I can
    point at one explicit config without layering discovered ones.
24. As an operator, I want a positional `PROFILE` argument that layers on top of
    the config, so that I can apply a context profile over my defaults.
25. As an operator, I want per-harness assets declared in the fab file, so that
    harness-specific config files install with the right harness.
26. As an operator, I want harness layouts expressed as declarative manifest
    data, so that adding a harness means adding a manifest rather than code.
27. As an operator, I want a selected artifact kind that a harness does not
    support to fail the run, so that a selected artifact is never silently
    skipped.
28. As an operator, I want both TOML and JSON accepted for every fab file, so
    that I can choose the format I prefer.
29. As an operator, I want ambiguous config detection, so that having both
    `fab.conf.toml` and `fab.conf.json` at the same scope fails instead of
    guessing.
30. As an operator, I want a composition with no rules to emit no instruction
    file (and remove a previously generated one), so that empty rule sets do not
    leave empty files behind.
31. As an operator, I want `modules_prefix` resolved relative to the file that
    declares it with `~` expansion, so that profiles are relocatable.
32. As an operator, I want a referenced profile to inherit the resolved
    `modules_prefix` unless it overrides it, so that I do not repeat the prefix
    in every profile.
33. As a fresh-machine operator, I want a checked-in canonical global config I
    can symlink or copy, so that setup is a single step.
34. As an operator, I want `fab` exposed through the Nix flake as a package and
    app, so that I can run it from `nix run` and my dev shell.
35. As an operator, I want the old build/link scripts and committed `build/`
    outputs removed, so that there is one source of truth and no stale
    generated files.
36. As an operator, I want the migration reflected in the living docs, so that I
    understand the new workflow and what was removed.

## Implementation Decisions

- **One stdlib-only Python package.** Add `src/fab/` using only the standard
  library (`tomllib`, Python >= 3.11, no third-party dependencies), runnable as
  `python3 -m fab` in development and exposed as `fab` via the flake.
- **CLI surface.** The command is `fab [options] link|copy [PROFILE]` with
  `--config`, `--output`, `--scope`, `--force`, and repeatable `--harness`.
  `link` and `copy` are required subcommands; options are accepted before or
  after the subcommand; `-h` is reserved for help so harness selection is
  always `--harness`. The agreed shape is:

  ```
  fab [--config FILE] [--output DIR] [--scope project|global] [--force]
      --harness HARNESS [--harness HARNESS ...] link|copy [PROFILE]
  ```

- **Selection and scope rules.** At least one `--harness` is required. `PROFILE`
  is an optional positional TOML/JSON file; when omitted, the resolved config is
  itself the composition root. `--scope` is explicit (`project` default, or
  `global`); it is never inferred from the output path. `--output` defaults to
  `.` for project scope and to the selected harness adapter's first resolvable
  global root for global scope. Global scope is limited to one harness per
  invocation; project scope may target multiple harnesses in one run.
- **Config layering.** `--config FILE` bypasses discovery and is not layered
  over discovered configs; a positional `PROFILE` layers on top of the config,
  or stands alone when no config is present. A run with no discovered config and
  no `PROFILE` is an input error; a lone `PROFILE` is valid when it supplies
  `modules_prefix` itself.
- **Exit codes.** `0` success, `2` usage/config/input errors, `1` destination
  conflicts, blocked writes, or I/O failures. All inputs are validated and the
  complete install/reconcile plan is built before any disk mutation; errors
  leave the destination unchanged.
- **Flat fab schema.** The top level is flat; cosmetic `[profile.*]` wrappers
  are rejected. The two semantic tables are `[config]` and `[assets]`; JSON
  mirrors the same object structure. The agreed shape:

  ```
  [config]
  modules_prefix = "~/…/src/modules"

  rules    = ["rules/contexts/coding.md"]
  agents   = ["agents/reviewer.md"]
  commands = ["commands/commit.md"]
  skills   = ["skills/my-project-memory/"]
  profiles = ["~/…/profiles/context/coding.toml"]

  [assets]
  opencode = ["opencode.json", "cli.json"]
  claude = []
  ```

- **`[config]`.** `modules_prefix` has no built-in default; it is required in
  the effective root config or in a selected profile when nothing above supplies
  it. Relative values resolve against the file that defines them and `~`
  expands. Referenced profiles inherit the resolved value unless they override
  it in their own `[config]`.
- **Top-level keys.** `rules`, `agents`, `commands`, `skills`, and `profiles`
  are lists of strings. `[assets]` maps a harness name to a list of paths
  relative to `<modules_prefix>/_harnesses/<harness>/`; only selected harnesses'
  entries are validated and installed, entries for other harnesses are ignored.
- **Path resolution.** Module paths resolve relative to `modules_prefix`;
  `~/...` and absolute paths stay absolute. Paths in `profiles` resolve relative
  to the file declaring them; `.toml` and `.json` references load by suffix,
  TOML by default.
- **Input errors.** Unknown keys, wrong types, missing files, missing referenced
  profiles, missing modules, unsupported artifact kinds, and cycles are input
  errors reported with file context.
- **Discovery.** Global: `~/.config/fab/fab.conf.toml` or `fab.conf.json`.
  Project: `./fab.toml` in the current directory. Both formats at the same scope
  fail as an "ambiguous config" input error. A project can be a copied profile
  or a thin file referencing profiles from a profile collection.
- **Layering and composition.** Discovery layers merge in order (global then
  project), then a positional `PROFILE` as the final layer; with `--config`,
  discovery is bypassed and the explicit config is the base layer. Merge is
  override-by-key: later scalars replace earlier scalars, a list key present in
  a later layer replaces the earlier list (so `rules = []` clears inherited
  rules), and absent keys inherit. After merge, `profiles` references resolve
  recursively: referenced profiles compose first in order, then the document's
  own lists append. A profile reached multiple times composes once; cycles fail
  with the reference chain shown. Resolved artifact sources are then
  deduplicated per kind, preserving first occurrence.
- **Rule rendering.** Rules are concatenated verbatim in resolved order into one
  harness instruction file, normalized to one blank line between modules and one
  trailing newline, with the marker header `<!-- Generated by fab. Do not edit. -->`.
  Both harnesses receive the same composed body.
- **Other artifacts.** Agents, commands, skills, and assets install unchanged.
  File names and skill directory names come from the source basename under the
  artifact root; assets preserve paths below their harness root. If a profile
  selects a kind a requested harness's layout does not define, the run fails
  naming the harness and kind.
- **`copy` vs `link`.** `copy` writes composed instructions plus real
  files/directories into the destination layout. `link` writes composed
  instructions as a regular generated file and makes non-rule artifacts symlinks
  to their resolved module sources. Collisions between two different sources
  targeting the same destination abort with a report before writing; reruns are
  idempotent.
- **Install state and reconciliation.** Installed targets are recorded in an
  install-state file under XDG state (`$XDG_STATE_HOME/fab/`, default
  `~/.local/state/fab/`), keyed by resolved absolute output path, scope, and
  harness. Each record stores target path, install mode, source, and a
  fingerprint (symlink target, or content digest for copies). On rerun, owned
  targets that still match their fingerprint are updated or removed (switching
  modes replaces an owned target safely); stale owned targets no longer selected
  are removed, including a generated instruction file when rules become empty.
  A modified owned target or an unowned path occupying a selected destination
  aborts the whole run before changes; `--force` overrides those refusals while
  whole-plan validation still happens before mutation.
- **Harness manifests.** Replace the `links.json` files with a declarative
  `fab.json` adapter manifest per harness, under
  `<modules_prefix>/_harnesses/<harness>/`. The code interprets manifests
  generically, so adding a harness is adding a manifest. The manifest carries
  the harness name, `assets_root`, `global_roots`, and `project`/`global`
  `layouts` mapping artifact kinds to install paths. The agreed shape:

  ```
  {
    "harness": "opencode",
    "assets_root": "_harnesses/opencode",
    "global_roots": ["$OPENCODE_CONFIG_DIR", "$XDG_CONFIG_HOME/opencode", "~/.config/opencode"],
    "layouts": {
      "project": { "instructions": "AGENTS.md", "agents": ".opencode/agent",
                   "commands": ".opencode/command", "skills": ".opencode/skill",
                   "assets": ".opencode" },
      "global":  { "instructions": "AGENTS.md", "agents": "agent",
                   "commands": "command", "skills": "skill", "assets": "." }
    }
  }
  ```

  The exact paths are verified against each harness's current documented layout
  and encoded as manifest data. A layout that omits a kind means that harness
  does not support it, and selecting it fails.
- **Repository migration.** Remove `scripts/build_config.py` and
  `scripts/link_config.py`; keep `scripts/skills_audit.py` and its tests. Delete
  committed `build/` outputs and the old Markdown profiles; drop the
  config-drift flake check. Keep `src/profiles/` as the active profile
  collection, converted to the flat schema with current module paths (the
  `rules/core/...` names and the actual skill directory names). Replace
  `src/config/fab.conf.json` with a checked-in canonical `src/config/fab.conf.toml`
  pointing at `src/profiles/`. Delete `src/profiles/example-schema.toml`. Update
  living docs (`docs/linking.md` to the fab workflow, `docs/rule-contexts.md`,
  `docs/editing-global-rules.md`, `AGENTS.md`, `src/AGENTS.md`); leave
  historical specs, ADRs, and `.scratch` records untouched. Restore/extend
  `flake.nix` with a `fab` package/app and checks for unit tests and the skills
  audit against `src/modules/skills`.

## Testing Decisions

- **Seam.** One seam: the `fab` CLI process boundary. Tests invoke `fab` as a
  subprocess against temporary homes, working directories, module trees, state
  dirs, and output roots, and assert on exit code, stderr/stdout, and the
  resulting filesystem. Tests never import `fab` internals.
- **What makes a good test.** Test external behavior only: the command-line
  contract, the files it installs or removes, and the exit codes it returns.
  Do not test internal module boundaries, function signatures, or intermediate
  data shapes.
- **Prior art.** The existing `tests/test_build_config.py`,
  `tests/test_link_config.py`, and `tests/test_skills_audit.py` all use this
  process-level command-line seam with temporary fixture trees. The `fab` tests
  follow the same pattern.
- **Coverage.** Discovery, precedence, `--config` exclusivity, positional
  profile layering, empty-list clearing, TOML and JSON parsing, and ambiguity
  errors; recursive profile references, relative/absolute/`~` path resolution,
  `modules_prefix` inheritance and override, cycles, repeated references,
  dedupe, and ordering; flat-schema validation, rejection of `[profile.*]`
  wrappers, unknown keys, and per-harness asset validation; all artifact kinds,
  rule composition formatting and marker, and no-rules behavior; project and
  global layouts, explicit scope only, multiple harnesses in project scope,
  single harness in global scope, and unsupported kinds; `link` vs `copy`,
  idempotent reruns, mode switching, state fingerprints, stale cleanup, refusal
  to overwrite modified or unowned targets, `--force`, collision detection, and
  no partial writes; and options before/after the subcommand, `-h` help, missing
  or unknown harness, missing or malformed manifests, missing modules, and exit
  codes.

## Out of Scope

- Rewriting, deduplicating, or merging rule prose.
- Moving or reimplementing the skills audit inside `fab`.
- Automatic harness detection or scope inference from output paths.
- Watch/daemon syncing, remote profile fetching, and profile lockfiles.
- Installing harness plugins beyond the selected config assets declared in
  manifest layouts.

## Further Notes

- The canonical vocabulary for this feature lives in `GLOSSARY.md` under
  "fab configuration": fab file, profile, config, composition, module, artifact,
  harness, and harness adapter. Use those terms throughout the implementation
  and its docs.
- ADR 0008 ("skills are project-owned") and ADR 0009 ("reversible defaults")
  bear on this work: skill selection is per-composition, and the harness and
  vendor choices stay config data rather than architectural commitments, which
  the manifest-driven harness adapter satisfies.
