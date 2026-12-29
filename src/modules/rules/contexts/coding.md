# Coding

<!--The engineering floor in `rules/contexts/engineering.md` applies first; these rules add code-level detail.-->

**R59 Skip heavy sections for small scripts.** For small scripts and repo tooling, skip the OOP and test-strategy sections; add type hints only where cheap.

<!--attribution: these rules are adapted from `https://kirill-markin.com/articles/claude-code-rules-for-ai/`-->

## Code Style

- **R60 Follow the codebase style.** Prefer the style choices below, unless the codebase has established conventions and code style - then follow the codebase, so new code looks like it was written by the same author. For design conflicts, prefer correctness first.
- **R61 Prefer functional over OOP.** Prefer functional programming over OOP
- **R62 OOP only for connectors.** Use OOP classes only for connectors and interfaces to external systems
- **R64 Follow DRY.** Avoid duplicate behavior unless the alternative is a worse abstraction.
- **R65 Prefer simple native solutions.** Prefer simple, native, vendor-recommended solutions and avoid premature abstractions
- **R67 No default parameter values.** Never use default parameter values - make all parameters explicit
- **R68 Write single-purpose functions.** Write simple single-purpose functions - no multi-mode behavior, no flag parameters that switch logic. If the user needs multiple modes, they will ask explicitly

## Error Handling

- **R70 Use specific error types.** Use specific error types that clearly indicate what went wrong
- **R71 Avoid catch-all handlers.** Avoid catch-all exception handlers that hide the root cause
- **R73 Retry external calls with warnings.** External API or service calls: this is the scoped exception to fail-fast; use retries with warnings, then raise the last error
- **R74 Clear error messages.** Error messages must be clear, actionable, and specific: explain what failed and why, include request params, response body, status codes, and avoid generic "something went wrong"
- **R75 Structured log fields.** Logging should use structured fields instead of interpolating dynamic values into message strings

## Libraries and Dependencies

- **R76 Modern stable package management.** Use modern stable, project-compatible package management, libraries, and language standards; prefer vendor-recommended patterns such as ESM when supported
- **R77 Install in project environments.** Install dependencies in project environments, not globally
- **R78 Dependencies in project config.** Add or update dependencies in project config files, not as one-off manual installs
- **R79 Read local dependency source.** If a dependency is installed locally, read its source code when needed instead of guessing, even if it is gitignored

## Testing

- **R80 Respect the repo test strategy.** Respect the repository test strategy and add only the minimum useful tests for the requested change
- **R81 Prefer smoke and integration tests.** Prefer smoke, integration, and end-to-end tests over narrow unit or implementation-coupled regression tests; do not test static text, prompts, or config unless behavior depends on them
- **R82 Mock only at boundaries.** Mock only at system boundaries (external APIs, time, randomness); use real integrations for your own code
- **R83 Use stable IDs in UI tests.** UI tests and automations must use stable IDs, test IDs, or accessibility IDs instead of visible text, and fail fast without fallback clicks

## Terminal Usage

- **R84 Prefer non-interactive commands.** Prefer non-interactive commands with flags over interactive ones
- **R85 Non-interactive git diff.** Always use non-interactive git diff: `git --no-pager diff` or `git diff | cat`

## Workflow

- **R86 Read before editing.** Read the existing code and relevant project instructions before editing
- **R88 Keep files small and cohesive.** Keep files small and cohesive; split by feature or responsibility when the project has no established structure
- **R89 Do not revert unrelated changes.** Do not revert unrelated changes
- **R90 Inspect instead of inventing.** If you are unsure, inspect the codebase instead of inventing patterns

## Documentation

- **R92 Uppercase files are meta documents.** Files that are usually uppercase, like README.md etc, signal "meta documents about the project" and are root-level.
- **R93 Code is primary documentation.** Code is the primary documentation - use clear naming, types, and docstrings
- **R94 Docs in docstrings.** Keep documentation in docstrings of the functions, classes, or modules they describe, not in separate files
- **R95 One doc file per topic.** Separate docs files only when a concept cannot be expressed clearly in code, and only one file per topic
