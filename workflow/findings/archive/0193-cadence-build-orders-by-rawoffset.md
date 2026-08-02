---
id: 0193
slug: cadence-build-orders-by-rawoffset
severity: high
disposition: implemented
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

## Resolution

`analysis/interpret/cadence_build.py:91` now reads `ORDER BY n.Offset, n.midiNote`,
matching `line.py:44` and the `3f7fed9` treatment of `cells_build` / `theme_build`. The
stream stays whole-piece (not partitioned by voice): `cadence_scan` filters to the bass
itself, and `_top_deg` needs every voice sounding at an offset. The reasoning is recorded
in a comment at the query.

**Reject fixture (E007):** `analysis/tests/cadence_build_test.py::check_approach_note_comes_from_the_offset_axis`
builds a piece whose bass notes sort in *opposite* order on the two axes — note 2 (deg2)
is first by `Offset` but second by `rawOffset`. On the `Offset` axis the approach is
deg5, giving the true **PAC**; on the `rawOffset` axis it is deg2, giving **IAC**.
Verified falsifiable: restoring `ORDER BY n.rawOffset` fails the test with
`[(2, 'IAC', 4, 1)] != [(2, 'PAC', 5, 1)]`. Both outputs are plausible, which is what
made the wrong axis silent (requantisation spec R1).

**Related site (§6.2 above) — treated, not changed.** `rows.py`'s `(rawOffset, -midiNote)`
is a deliberate *identity* order pinned to the `.note` serialisation and the corpus
reader; changing it to `Offset` would break that documented alignment. The real gap was
that the re-sort obligation was never written down, so the module docstring now states
it: the emitted values are on the quantised axis, the row order is not, and any
positional consumer must re-sort by `(offset, midi)` first.

`tCadence` / `tSection` must be rebuilt for the change to reach stored data — folded into
the requantisation project's single corpus rebuild (spec §5.6), not run standalone.
