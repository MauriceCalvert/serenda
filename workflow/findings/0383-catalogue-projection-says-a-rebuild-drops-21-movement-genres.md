---
id: 383
slug: catalogue-projection-says-a-rebuild-drops-21-movement-genres
severity: medium
disposition: open
scope: corpus.tools.canonical.catalogue_coverage
rules: []
blocked_by: []
---

## Problem

`catalogue_agreement.cmd`, run read-only from the main checkout on 2026-09-15, reports agreement GREEN
but projects movement-genre coverage FALLING at the next rebuild:

```
PROJECTED after the next rebuild -- movement genre: 775 -> 754 of 1313 (57.4%); 41 unreachable (single ordinal, finding 0252)
0 movement(s) would newly gain one
AGREEMENT GREEN: every encoded ordinal of an enumerated work is named
```

So 21 movements that carry a genre in the built `canonical.db` (file dated 2026-08-25) get none from
`catalogue_coverage.project`, and no movement gains one. Neither input has moved since the build:
`docs/Tier6_Reference/bach_catalogue.yaml` was last committed at `69fc4630` (2026-08-03), and
`src/corpus/tools/canonical/catalogue_coverage.py` has no commit after that either. The 775 -> 754
figure is recorded nowhere in docs, `workflow/todo.md` or the findings.

The two readings need opposite fixes:

- **The projection is incomplete.** It models the build's genre join (`file_plan`) with #0252's two
  rules. If the build applies a third, the gate the catalogue-authoring workflow runs on reports a false
  baseline, as rule 2's omission once under-reported by 189 movements.
- **The rebuild really would strip 21 genres.** Something on the build path changed after the
  2026-08-25 build, and `build_canonical` would carry that data loss past certify without a word.

## Repro

From the main checkout:

```
tools\corpus\catalogue_agreement.cmd
```

Read the `PROJECTED` line. The 21 are the movements whose `tMovement` genre is set in `canonical.db`
while `catalogue_coverage._projected_genre` returns an empty genre for them.

## Why its own session

It is read-only corpus analysis over `canonical.db` (main checkout only), and it must be settled before
the next `build_canonical`: which reading is true decides whether the projection or the build is wrong.
The survey close-out that surfaced it only corrected the wrapper's exit-code comment.
