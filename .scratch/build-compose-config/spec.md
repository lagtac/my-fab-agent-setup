# Spec: Build and compose agent configuration from profiles

Status: ready-for-agent

## Problem Statement

The source tree now holds shared content by artifact type, but each harness still loads rules separately. OpenCode reads a rules glob through its instructions setting, and Claude Code imports individual rule files through `@` references. Neither harness consumes one composed file, and context rules still sit as raw content rather than profiles that select modules.

This setup has five costs:

- Harness adapters duplicate loading logic and can drift from the shared rules.
- A rule can load twice when both a harness entry file and an instructions glob or import list include it.
- Context rules have no uniform profile shape, so projects point at source files directly.
- Generated content has no deterministic render check, so drift is invisible.
- A build output is not wired into the harness roots, so a fresh checkout needs manual symlinks before an agent can use it.

The developer wants one profile-driven build to compose the source modules into single files for both harnesses and for project context opt-in, plus a tiny command that links a build to the harnesses named on the command line. Done means one build command and one link command with the desired harness names leave a ready-to-use client configuration; the developer can then start working with the agent.

## Solution

Add a Python build script that reads ordered profile lists and concatenates their selected modules into deterministic generated files.

Move the four context rule bodies into the shared rule modules, and keep every context profile as a one-line ordered selection of its module. The default global profile selects the shared instruction file and the universal rule modules in explicit order.

Render the default global profile to the OpenCode `AGENTS.md` and Claude `CLAUDE.md` targets with the same composed body. Render each context profile to a built context file. Keep all generated outputs committed so project references resolve from a checkout.

Add a check mode that compares fresh renders with the committed files without writing. Wire that check into the flake checks as a drift gate. Update the harness configuration to stop loading rules through separate directories, globs, or imports, and point project context references at built files.

Add a tiny link script that symlinks the built instruction files into the harness roots named as arguments. It does exactly that one job: map `opencode` and `claude` to their instruction file paths, create parent directories when missing, replace existing symlinks, and refuse to overwrite real files. It has no manifest reader, no report or check mode, no stale-link cleanup, and no harness detection.

Setup is the two commands in order, with no wrapper script. Test both scripts only through their command-line boundaries with temporary fixture trees.

## User Stories

1. As a developer, I want profiles to be plain ordered module lists, so I can change composition without editing a script.
2. As a developer, I want one module path per line relative to the source root, so profile files stay readable and diff cleanly.
3. As a developer, I want `#` lines to act as comments, so I can annotate profiles.
4. As a developer, I want blank lines ignored, so I can group profile entries visually.
5. As a developer, I want profiles to list every module explicitly, including the instructions file, so there is no hidden core order.
6. As a developer, I want module order to come only from the profile, so output order is predictable.
7. As a developer, I want context rule bodies stored as modules alongside universal rules, so all content has one shape.
8. As a developer, I want each context profile to select its context module, so context outputs use the same profile mechanism as global outputs.
9. As a developer, I want the default global profile to select the current active instruction and universal rule content, so runtime behavior is preserved.
10. As a developer, I want the build to copy each module's content verbatim, so composing files does not rewrite prose.
11. As an agent, I want modules joined with one blank line, so headings remain separate without extra spacing.
12. As an agent, I want generated files to end with one newline, so diffs stay stable.
13. As an agent, I want a generated-file comment at the top, so nobody edits generated output by hand.
14. As a developer, I want the same composed body rendered to the OpenCode and Claude instruction files, so both harnesses see identical rules.
15. As a developer, I want no Claude-specific wrapper or `@` imports left in the composed output, so Claude loads one file without double-loading.
16. As a developer, I want the default global profile rendered to both harness instruction files, so one source orders both adapters.
17. As a developer, I want each context profile rendered to its own built context file, so projects opt in by referencing generated output.
18. As a developer, I want other global profiles left unrendered until used, so the build does not fail on future profile drafts.
19. As a developer, I want generated outputs committed, so references work from a clean checkout.
20. As a developer, I want the build script to write all outputs by default, so regenerating files is one command.
21. As a developer, I want `--check` to compare fresh renders with files on disk, so stale generated files are detectable.
22. As a developer, I want `--check` to write nothing, so CI and flake checks do not mutate the tree.
23. As a developer, I want `--check` to print drift details to stderr, so failures name the files that need regeneration.
24. As a developer, I want exit code 0 for a clean run, 1 for drift, and 2 for usage or input errors, so callers can distinguish failure kinds.
25. As a developer, I want `--root` and `--out` options, so tests can run against temporary fixture trees.
26. As a developer, I want missing profiles, missing modules, and malformed lists to fail clearly, so broken source trees do not silently render partial output.
27. As a developer, I want repeated renders to produce identical bytes, so the drift check does not report false positives.
28. As a developer, I want the build to create missing output directories, so a fresh fixture tree can render directly.
29. As a developer, I want OpenCode instruction config to stop loading the rules directory, so rules are not loaded twice.
30. As a developer, I want OpenCode to keep loading its code-mode instruction file, so that behavior is unchanged.
31. As a developer, I want the Claude wrapper template removed, so no dead adapter file remains.
32. As a developer, I want project context references pointed at built context files, so projects consume generated output.
33. As a developer, I want repository docs and root guidance updated to built paths and the two-command setup, so nobody follows stale references.
34. As a developer, I want a dedicated flake check that runs the build in check mode, so `nix flake check` catches generated drift.
35. As a developer, I want existing tests and skills audit checks to keep passing, so the build integration adds no regression.
36. As a developer, I want the build script tested through its command-line boundary, so tests survive internal refactors.
37. As a developer, I want build test fixtures to cover write mode, check mode, errors, contexts, and ordering, so the full contract is exercised.
38. As a developer, I want rule content left unchanged during this work, so content dedupe remains a separate decision.
39. As a developer, I want the preserved experiment collections untouched, so unloaded source stays available for future decisions.
40. As a developer, I want the link script to accept only the harness names I pass, so unnamed harnesses and unrelated files are left untouched.
41. As a developer, I want `opencode` and `claude` mapped directly to their instruction file targets, so linking needs no manifest or config discovery.
42. As a developer, I want the link script to create parent directories and replace existing symlinks, so linking works on a fresh tree and is safe to rerun.
43. As a developer, I want the link script to refuse a target occupied by a real file or directory with a clear error, so it never clobbers unrelated configuration.
44. As a developer, I want clear usage errors for missing or unknown harness names, so I can tell a typo from a filesystem problem.
45. As a developer, I want a `--build-dir` option, so link tests use temporary build roots.
46. As a developer, I want build followed by link for the chosen harnesses to leave a ready-to-use client configuration, so I can start the agent without manual symlinks.
47. As a developer, I want linking idempotent and later builds to update linked files in place, so editing rules needs only a rebuild.
48. As a developer, I want the link script tested through its command-line boundary with temporary build trees and homes, so tests never touch the real machine.

## Implementation Decisions

- **Profile format.** A profile is a Markdown file interpreted as an ordered list. Non-empty, non-comment lines are module paths relative to the source root. `#` starts a comment. The format needs no YAML or JSON parser.
- **Context modules.** The four context rule bodies become modules under the shared rules tree. Each context profile becomes a one-line profile selecting its module, so contexts use the same profile shape as global profiles.
- **No hidden core.** The build script prepends no hardcoded modules. The default global profile explicitly lists the instructions file and every universal rule module in order.
- **Composition format.** The build preserves module content verbatim, normalizes module boundaries to one blank line, ends the output with one newline, and prepends the generated comment `<!-- Generated by scripts/build_config.py. Do not edit. -->`.
- **Harness body.** The OpenCode `AGENTS.md` and Claude `CLAUDE.md` outputs render the default global profile with the same body. No harness-specific wrapper remains.
- **Paths and output mapping.** The default source root is `src/` and the default output root is `build/`, both under the repository root. The default global profile renders to `build/AGENTS.md` and `build/CLAUDE.md`. Each context profile `<name>.md` renders to `build/contexts/<name>.md`. Other global profiles are not rendered yet. `--root` and `--out` override the source and output roots.
- **Commit policy.** Generated outputs are tracked in git so project references resolve from a checkout. The build tree is not ignored.
- **Build CLI.** `scripts/build_config.py` writes all outputs by default. `--check` renders in memory, compares with disk, writes nothing, prints drift to stderr, and returns 0 for clean, 1 for drift, and 2 for usage or input errors.
- **Input errors.** Missing source root, missing profile, missing module, unreadable module, or invalid profile line fail with exit code 2 and a clear message. Missing output files count as drift in check mode.
- **Determinism.** Output depends only on profile and module contents. Repeated renders produce identical bytes.
- **Build style.** Small plain functions, no classes or generic framework, no options beyond those specified.
- **Link script.** `scripts/link_config.py` takes an optional `--build-dir` (default `build/`) followed by one or more harness names. Its only mapping is `opencode` → `~/.config/opencode/AGENTS.md` from `<build-dir>/AGENTS.md` and `claude` → `~/.claude/CLAUDE.md` from `<build-dir>/CLAUDE.md`.
- **Link behavior.** Validate every requested harness name and source file and check every target before changing anything. Create missing target parent directories, replace an existing symlink, and create the symlink. If a target is a real file or directory, do not replace it. Missing or unknown harness names and missing build files exit 2 with a clear message and usage; a blocked target exits 1 without changing any target. Successful linking exits 0. Rerunning is a no-op when symlinks already point at the built files.
- **Link style.** One small mapping, small plain functions, no classes, no manifest parsing, no link report or check mode, no stale-link cleanup, no harness binary detection, and no options beyond `--build-dir`.
- **Setup flow.** Setup is `python3 scripts/build_config.py` followed by `python3 scripts/link_config.py opencode claude`, naming only the harnesses in use. There is no wrapper or orchestration script.
- **Harness manifests.** `src/_harnesses/*/links.json` are left untouched and are not read by either script.
- **Harness config.** OpenCode instruction config drops the rules glob and keeps only the code-mode instruction file. The Claude wrapper template is removed because the built file replaces it. Existing links for skills, commands, agents, and harness config files are outside this workflow and left alone.
- **Project context references.** The repository's own project-level context references and the rule-context documentation point at built context outputs.
- **Documentation and onboarding.** Update `docs/linking.md`, the rule-context and editing docs, root guidance, and fresh-machine steps to the two-command flow and built paths.
- **Drift check.** A dedicated flake check runs the build script in check mode, so the project done check includes generated-file drift.
- **Preservation.** Rule prose, context prose, experiments, skills, commands, agents, and harness plugins are not rewritten in this change.

## Testing Decisions

- **One seam.** Test only through each script's command-line process boundary. Do not import internal functions or assert on internal structure.
- **Good test shape.** A good test invokes the script with arguments, inspects exit code, stderr, and written files or symlinks, and uses temporary directories. It asserts external behavior, not implementation shape.
- **Build write mode.** Cover rendering the default global profile to both harness outputs, rendering context profiles to context outputs, exact generated comment and join formatting, deterministic repeated bytes, and creating missing output directories.
- **Profile parsing.** Cover comments, blank lines, explicit ordering, and errors for missing modules and invalid lines.
- **Build check mode.** Cover clean exit 0 with no writes, drift exit 1 with useful stderr, missing output exit 1, and no mutation when check mode fails.
- **Build error handling.** Cover missing source root, missing profile, and unreadable or invalid input returning exit code 2.
- **Build fixture options.** Cover `--root` and `--out` so tests never touch the real source tree or build tree.
- **Link behavior.** Use a temporary build tree and temporary home. Cover both harness mappings, linking only named harnesses, creating parent directories, replacing wrong or dangling symlinks, idempotent rerun, unknown or missing harness names exiting 2 with usage, missing build files exiting 2, and a real file or directory target exiting 1 without changing any target.
- **Combined flow.** Run the build script and then the link script against temporary fixtures and verify the harness instruction symlinks resolve to the built files with identical content, a later rebuild changes content through the existing links, and context outputs exist without linking.
- **Integration check.** The flake drift check runs against the real repository outputs. Process-level unit tests use temporary fixtures only. Link checks against real home directories are run by the developer after setup, not inside the hermetic flake.
- **Prior art.** Follow the process-level testing style of the existing skills audit tests: subprocess call, temporary directories, assertions on exit code, stderr, and resulting files.

## Out of Scope

- Rewriting, deduplicating, or merging rule content.
- Deciding the final wording standard for rules.
- Adding a minimal global profile or any new rule content.
- Profile inheritance, includes, or conditional composition.
- Harness-specific wrappers, preambles, or transformation of module content.
- Rebuilding or replacing the skills audit.
- Manifest-driven linking, report or check modes for links, stale-link cleanup, harness detection, and environment-based harness root discovery.
- Managing or relinking skills, commands, agents, or harness config files.
- Live harness loading verification on the developer machine.
- Editing preserved experiments.
- Committing the already-staged source reorganization as part of this spec.

## Further Notes

- This work builds on the source-tree reorg already in the working tree: shared content is under the source tree, harness adapters are under the source harness tree, and the default global profile exists provisionally.
- The current default global profile order is instructions, critical thinking, communication, skills, plan, then git. That order matches the agreed composition order.
- The generated marker names the build script path directly because it tells humans and agents which command owns the file.
- The old `link_harnesses.py` design is not restored. The link script is deliberately tiny: two harness names mapped to two instruction paths, with no manifest or generic link engine.
- `src/_harnesses/*/links.json` remain in the tree untouched even though the two scripts do not consume them.
- Historical docs under the drafts and handoffs folders keep old paths on purpose; they are records, not live instructions.
