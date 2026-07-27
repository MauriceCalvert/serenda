---
id: 0194
slug: tnote-beat-stale-after-rebar
severity: low
disposition: implemented
scope: gestures/tools/bach_clean
rules: []
blocked_by: []
---

# `tNote.beat` is never recomputed, so it goes stale whenever `Offset` or the metre changes

## Repro

`a17dc76` made `tNote.bar` a **derived** column — `rebar.py` recomputes it from
`tNote.Offset` plus the per-change `tTimeSignature` (`rebar.py:35`, `:50-53`), reached
through `p6_hygiene`. `67a01a3` then made the metre itself MIDI-authoritative and rebar
segment-aware.

`tNote.beat` received no such treatment. **No phase of the clean build recomputes it.**
It is carried through from the upstream `bach.db` extractor, which derived it from the
old (often wrong) whole-piece metre — the very defect `67a01a3` fixed for `bar`.

So after a clean build, `bar` is correct and `beat` may not be, for the same piece and
the same note.

## Impact

Currently cosmetic rather than a correctness break. `beat` is loaded into
`NoteRow.beat` (`analysis/decoration/rows.py`) and exposed by the `vNoteDeco` and
`vNoteRole` views, but no computation consumes it — `beat_strength` is derived from
`Offset` minus the bar start, not from `beat`. It is a stale display column.

It becomes a real defect the moment any consumer trusts it, and the requantisation
project (`docs/Tier3_Design/requantisation_spec.md`) will move every `Offset`, widening
the gap.

## Fix

Either extend `rebar.py` to recompute `beat` alongside `bar` from the same segment
arithmetic — it already has the metre and the bar start in hand, so the marginal cost is
one expression — or drop the column outright and delete it from the two views. Do not
leave a third state where it is present but untrustworthy.

Prefer extending rebar: dropping the column is an interface change for the views, and
`beat` is genuinely useful once correct.

## Resolution

Extended `rebar.py`, as the finding preferred. `_bar_at` became `_bar_beat_at`, returning both
off the same segment arithmetic, so `bar` and `beat` cannot disagree for a note: whatever
segment and bar-start produced the bar produced the beat.

### The convention was measured, not assumed

No phase of the clean build has ever written `beat`, so the only record of its meaning was the
data. Probed on a scratchpad COPY of `bach_clean.db` over 120 pieces, deliberately without
reading `tTimeSignature` (the on-disk artefact predates `67a01a3` and its table has no `onset`
column — see the spec's §3.6 note about not benchmarking against that file):

- **1-based.** The minimum beat was exactly 1.0 in all 120 pieces.
- **Denominator units.** Within a bar, `d(beat)/d(Offset)` was exactly 2.0, 4.0, 8.0 or 16.0
  for 98.6% of bars — i.e. the metre's denominator, not a fixed quarter-note beat.

So `beat = 1 + offset_in_bar * denominator`.

The 1.4% residue was the defect itself, and it is worth recording as the shape of the bug: in
piece 45 the notes at Offset 0.25 and Offset 1.125 both carried `beat = 1.0` while sitting in
the same *recomputed* bar. `bar` had been rebarred against the MIDI-authoritative metre;
`beat` still described the old whole-piece metre.

### Guard and precision

`_bar_beat_at` asserts the beat lands in `1 .. 1 + numerator`. That is falsifiable rather than
decorative: it fires exactly when a metre change did not fall on a bar boundary, which is the
one assumption `rebar` has always made and never checked. Beat is rounded to 6 decimals
(`_BEAT_DP`) because the arithmetic is float and a bar boundary can land at -3e-7; real note
values need at most 4 decimals, so nothing is lost and 1.75 is not stored as
1.7500000000000002.

`run()` now also reports `beats_fixed`.

### Tests

`gestures/tests/bach_clean_rebar_test.py` gains two checks, and the fixtures are built so a
bar-only implementation fails them:

- `check_beat_is_recomputed_in_denominator_units` — every fixture note carries a bogus stored
  `beat = 7.0` that no correct arithmetic produces, so `beats_fixed == 8` proves the column is
  genuinely rewritten rather than left alone.
- `check_beat_tracks_position_inside_the_bar` — a 3/4 piece whose last two notes are the
  downbeat of bar 2 and an off-beat eighth (beat 2.5). Every row starts at `beat = 1.0`, which
  is precisely what a bar-only rebar leaves behind: `bar` goes 1,1,1,2,2 correctly while
  `beat` stays 1.0. Only those last two rows separate the two implementations, so the fixture
  would be toothless without them.

`p6_hygiene`'s docstring updated in the same commit — it described rebar as writing
`tNote.bar` alone.

### Takes effect only at the next rebuild

`beat` is corrected by the phase, so the stored column stays stale until the corpus is rebuilt.
That is spec Step 6, which this finding was batched into.
