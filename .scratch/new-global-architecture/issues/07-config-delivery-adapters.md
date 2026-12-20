# Decide config delivery, adapters, and drift checks

Type: grilling
Status: resolved
Blocked by: 01

## Question

How does the new configuration under `src/` reach each harness, and how is drift prevented?

Settle:

- Layout under `src/` consistent with `src/AGENTS.md`; which files are shared across harnesses and which are per-harness.
- Harness manifests (`src/_harnesses/*/links.json`) and `scripts/link_harnesses.py` changes for the new layout.
- What CI checks run: `nix flake check`, unit tests, skills audit, link check, generated config drift.
- Fresh-machine onboarding steps and version pinning records.
- How skills lock updates are performed (`skills-lock.json`).

Output: child spec for harness adapters and config delivery.
