## 2026-07-27 (20:43) — Step 2: timing-provenance scan + timing_unreliable flag

Requantisation spec §7 Step 2. Pure measurement, no note data touched.

## What landed

`gestures/tools/bach_clean/provenance.py`, wired into Phase 6 between `occasion_relabel`
and `rebar` -- the slot requantise will occupy, since requantise must see the flag. Writes
two tMeta types and nothing else:

- `timing_exactness` for EVERY piece (the fraction of notes that fit), so a later
  re-threshold needs no re-scan;
- `timing_unreliable = 'off_grid'` for the pieces that fail.

Grids live in `gestures/tools/bach_clean/constants.py` per spec §5.2b -- no `src` import,
the packaging boundary stays shut.

## The measurement changed the design

Predicted from §3.1 that ~9 pieces would fall below 99%. The real distribution is far
sharper AND the single-grid metric turned out to be wrong-headed: escalating coarse (3840
= 2^8*3*5) -> fine (23040 = 2^9*3^2*5) per D2 rescues **23 pieces the coarse grid alone
would have condemned**, and they are almost all WTC Book II (BWV 870-885) -- one
contiguous contributor block, exactly §3's per-contributor pattern. Their values need one
further factor of 2 and of 3: nested triplet subdivision, not damage. A single-grid
checker would have flagged 31 perfectly notatable pieces as unreliable.

Final: 851 coarse-exact + 23 fine-rescued = **874 of 882 quantisable; 8 genuinely
off-grid**. Both `rawOffset` AND `rawDuration` are tested, since requantise writes both.

**No threshold to tune** -- the worst kept piece is 100.0%, the best flagged piece 99.5%.
The predicate is "every note fits, or the piece is flagged", which is D3's whole-piece
rule with no arbitrary constant in it.

Visible cost of D3, worth the operator seeing: BWV0568 Prelude loses full requantisation
over 12 notes out of 2,565. `timing_exactness` is stored so that call is revisitable.

Verified on a COPY of bach_clean.db in the scratchpad (D6: never mutate the source; copy
deleted after). Prediction stated before the run matched exactly:
`{scanned: 882, coarse_exact: 851, fine_rescued: 23, unreliable: 8}` in 1.3s over 1.04M
notes.

## Tests

`gestures/tests/bach_clean_provenance_test.py` -- four fixtures, two of them rejects:
a nested-triplet piece a single-grid checker gets WRONG (must not be flagged), and two
off-grid pieces a generous-denominator checker gets wrong (must be flagged) -- one failing
on rawOffset, one on rawDuration, proving both columns count. Plus a re-scan idempotency
check.

## Spec updates (same commit, doc drift is a defect)

New §3.5 with the two-stage table and the 8 named pieces; §5.4's Phase-6 chain now reads
midi_populate -> provenance -> requantise -> rebar -> views; the `bar_unreliable`
interaction became "flags requantise must consult and SKIP", now covering
`timing_unreliable` too, with the note that the §9 certify gate must exempt exactly the
skipped set rather than silently pass untouched pieces; Step 2 marked done.

## Checks

gestures 62 passed; analysis 118 passed / 17 skipped; lawcheck clean; validate 189 valid.
No `src/` change, no composition, no Bob/Chaz gate. Corpus NOT rebuilt -- that is Step 6's
single batched rebuild.
