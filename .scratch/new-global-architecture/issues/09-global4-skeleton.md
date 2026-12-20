# Build the new source layout skeleton

Type: task
Status: resolved
Blocked by: 04, 06, 07

## Question

Create the initial layout under `src/` and wire it into the harness link manifests, implementing the decisions from the ruleset, permissions, and delivery tickets.

Done when:

- The new layout under `src/` exists with placeholder-free initial content.
- Harness manifests link it; `python3 scripts/link_harnesses.py --check` passes.
- Existing checks (`python3 -m unittest discover -s tests -v`, skills audit, `nix flake check`) pass.
- Answer records the layout created and any deviations.
