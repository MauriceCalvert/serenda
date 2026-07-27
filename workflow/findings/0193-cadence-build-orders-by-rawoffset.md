---
id: 0193
slug: cadence-build-orders-by-rawoffset
severity: high
disposition: open
scope: analysis/interpret
rules: []
blocked_by: []
---

# `cadence_build` orders the voice stream by `rawOffset` but compares quantised `Offset`

Commit `3f7fed9` ("T7 faithfulness certify + T5 offset-axis fix") repaired exactly this
defect in `cells_build` and `theme_build`, changing them to `ORDER BY Offset, midiNote`
because they had ordered by `rawOffset` while storing and comparing the quantised
`Offset`. **The fix landed one file short.**

## Repro

`analysis/interpret/cadence_build.py:85`:

```sql
... WHERE t.piece = ? ORDER BY n.rawOffset
```

The resulting list is then consumed **positionally** by `cadence_scan.py`:

- `final_arrival` indexes `bnotes[-_FINAL_REGION:]` and `bnotes[i-1]`
- `interior_arrivals` breaks on `n.offset >= final_onset`

Every value it stores and compares is the quantised `Offset`. The two axes are
different: the upstream quantiser can collapse distinct `rawOffset` values onto one
`Offset` (and, for dotted notes, move them by up to a third of their length — see
`docs/Tier3_Design/requantisation_spec.md` §2.2). Wherever the two orderings disagree,
the positional indexing picks the wrong approach note and therefore the wrong
approach/arrival degree.

## Why it is being filed now

It is a **blocker** for the requantisation project. Requantising `Offset`/`Duration`
from the raw values changes the relationship between the two axes for ~5.68% of notes,
so any latent disagreement becomes an active one. The fix must land before the
requantise phase is written.

## Fix

Change to `ORDER BY n.Offset, n.midiNote`, matching the `3f7fed9` treatment of
`cells_build` / `theme_build`. Rebuild `tCadence` / `tSection` and re-run
`certify_build`.

## Related

`analysis/decoration/rows.py:29` has the same `ORDER BY n.rawOffset` but is currently
**benign**: every Tier-1 consumer either re-sorts by `(offset, midi)` (`line.py`,
`figures._by_voice`, `slices.frames`, `nct_context.ordered_voices`,
`nct_suspension._voice_index`) or is order-independent (`metrics`, `spans`, `keyarea`).
It is one careless consumer away from the same bug and should be given the same
treatment or an explicit comment stating the contract.
