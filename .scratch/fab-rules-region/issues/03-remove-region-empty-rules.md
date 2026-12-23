# 03: Remove the region when rules are empty

**What to build:** When the composed rules list is empty, fab removes the region
from a region-owned instruction file and keeps the file and its hand-authored
prose. When no prose remains after removing the region, the whole file is
removed. This is a distinct cleanup path from stale-target removal.

**Blocked by:** 01 (Rules region: compose and install)

**Status:** resolved

- [ ] Running fab with an empty rules list against a region-owned instruction file removes the region (markers and body) and preserves the remaining prose.
- [ ] When the file holds only the region and no prose outside it, an empty rules list removes the whole file.
- [ ] Re-running with rules restored re-appends the region after the preserved prose.
- [ ] The existing "empty rules removes a previously generated whole file" behavior still holds for files that are not region-owned.

## Comments

Resolved on integration branch `fab-rules-region`. An empty rules list strips the region from a region-owned file and preserves remaining prose, deleting the whole file only when no prose remains; the state record is dropped so a later run with rules restored appends fresh. Legacy whole-file (non-region) removal is unchanged.
