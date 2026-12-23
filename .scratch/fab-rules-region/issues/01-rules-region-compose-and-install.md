# 01: Rules region: compose and install

**What to build:** `fab` renders composed rules inside a marker-delimited region
bounded by `<!-- fab:rules:start -->` and `<!-- fab:rules:end -->`, and installs
it as the instruction file. A fresh install writes rules-only content wrapped in
the region, with the generated marker as the first line inside. An existing file
with both markers gets only its region body replaced, preserving everything
outside. The install state records the instruction file as region-owned, and the
ownership fingerprint covers only the region body. Reruns are idempotent; editing
prose outside the region is preserved, editing inside is refused unless `--force`
clobbers it. Rules stay a regular rendered file in both `copy` and `link` modes,
and both harnesses receive the same region semantics.

**Blocked by:** None (can start immediately)

**Status:** resolved

- [ ] A fresh install into a project with no instruction file writes a rules-only file bounded by the start and end markers, with the generated marker as the first line inside the region.
- [ ] A rerun against an unmodified file leaves it byte-for-byte identical.
- [ ] An existing file with both markers has only its region body replaced; hand-authored text outside the region is unchanged.
- [ ] Editing text outside the region does not cause a rerun to refuse, and the next run preserves that text.
- [ ] Editing text inside the region causes a rerun to refuse (exit 1) and leaves the file unchanged.
- [ ] `--force` overwrites an edited region while preserving prose outside it.
- [ ] In `link` mode the instruction file is still a regular rendered file, not a symlink.
- [ ] Targeting both harnesses in project scope writes the same region semantics into each harness's instruction file.
- [ ] The install state records the instruction file as region-owned, and the recorded fingerprint reflects only the region body.

## Comments

Resolved on integration branch `fab-rules-region`. Rules render inside a marker-delimited region bounded by `<!-- fab:rules:start -->` / `<!-- fab:rules:end -->`, with the generated marker as the first line inside. Fresh install, idempotent rerun, replace-region-only, edit-outside-preserved / edit-inside-refused, `--force`, link-mode regular file, both harnesses, and region-owned state with a region-body-only fingerprint are implemented and tested (`tests/test_fab.py`, 87 passing).
