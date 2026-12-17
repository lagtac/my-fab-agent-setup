# Source tree

This directory holds the source for the shared agent configuration:

- `skills/`, `commands/`, `agents/`: canonical corpora shared across harnesses.
- `rules/`: global rule modules, including context modules under `rules/contexts/`; the default profile selects them.
- `profiles/`: ordered module lists for global profiles and context profiles. The build composes them into `build/`.
- `_harnesses/<harness>/`: harness-specific config, manifests, and plugins.
- `experiments/`: unloaded experiments preserved from earlier collections.
