# Coding

<!-- The engineering floor in `rules/contexts/engineering.md` applies first; these rules add code-level preferences for coding projects. -->

## Code Style

- **R59 Scale complexity to the task.** For small scripts and repo tooling, skip unnecessary OOP and elaborate test strategies. Add type hints where useful and inexpensive; keep verification proportionate to the task.
- **R60 Follow the codebase style.** Follow established conventions so new code looks like it belongs in the project. Where conventions conflict with correctness, prefer correctness.
- **R61 Prefer functional over OOP.** Prefer functional programming over OOP.
- **R62 Restrict OOP to clear use cases.** Prefer OOP classes for connectors and interfaces to external systems. Use classes elsewhere only when encapsulation or polymorphism provides a clear advantage.
- **R64 Follow DRY.** Avoid duplicate behavior unless the alternative introduces a worse abstraction or unnecessary coupling.
- **R65 Prefer simple native solutions.** Prefer simple, native, vendor-recommended solutions. Avoid premature abstractions.
- **R67 Avoid default parameter values.** Prefer explicit parameters over implicit defaults. Use default values only when they represent a clear, intentional convention or are required by the API or framework.
- **R68 Write single-purpose functions.** Write simple, single-purpose functions. Avoid unnecessary multi-mode behavior and flag parameters that switch between unrelated operations.

## Error Handling

- **R70 Use specific error types.** Use specific error types that clearly indicate what went wrong, following language and framework conventions.
- **R71 Avoid catch-all handlers.** Avoid catch-all exception handlers that hide the root cause or silently suppress failures.
- **R73 Retry external calls deliberately.** Retry transient failures from external services using bounded retries and backoff. Respect idempotency and avoid retrying permanent failures. Report exhausted retries and raise the final error.
- **R74 Clear error messages.** Error messages must be clear, actionable and specific. Include relevant operation context, safe request parameters, status codes and sanitized response details. Never expose secrets or sensitive data.
- **R75 Structured log fields.** Prefer structured logging fields over interpolating dynamic values into message strings.

## Libraries and Dependencies

- **R76 Modern stable dependencies.** Use modern, stable, project-compatible packages, language standards and vendor-recommended patterns, such as ESM where supported.
- **R77 Install in project environments.** Install dependencies in project environments, not globally, unless the tool explicitly requires otherwise.
- **R78 Dependencies in project config.** Add or update dependencies in project configuration files, not as one-off manual installs.
- **R79 Read local dependency source.** When documentation, types and existing usage are insufficient, inspect locally installed dependency source instead of guessing.

## Testing

- **R80 Respect the repo test strategy.** Respect the repository's testing conventions and add only the minimum useful tests for the requested change.
- **R81 Prefer smoke and integration tests.** Prefer smoke, integration and end-to-end tests over narrow, implementation-coupled unit tests. Use unit tests when they provide meaningful, focused coverage. Don't test static text, prompts or configuration unless behavior depends on them.
- **R82 Mock only at boundaries.** Prefer real implementations for application code. Mock or fake external dependencies and other collaborators when necessary for isolation, determinism or impractical integrations.
- **R83 Use stable IDs in UI tests.** UI tests and automations should use stable IDs, test IDs or accessibility IDs instead of unstable visible text. Fail fast rather than using arbitrary fallback clicks.

## Terminal Usage

- **R84 Prefer non-interactive commands.** Prefer non-interactive commands with flags over interactive ones.
- **R85 Non-interactive git diff.** Use `git --no-pager diff` to avoid interactive pagers.

## Workflow

- **R88 Keep files small and cohesive.** Organize files around clear responsibilities, following the established project structure. Split files when doing so improves cohesion and maintainability, not merely to meet arbitrary size limits.
- **R89 Preserve unrelated changes.** Never revert or overwrite unrelated existing changes.

## Documentation

- **R93 Code is primary documentation.** Prefer clear naming, types and concise docstrings to explain implementation. Document architectural decisions and broader concepts separately when necessary.
- **R94 Docs in docstrings.** Keep documentation close to the functions, classes or modules it describes. Use separate documentation when a concept spans multiple components or requires broader explanation.
- **R95 One doc file per topic.** Organize documentation by topic. Avoid unnecessary fragmentation or multiple competing documents covering the same subject.
