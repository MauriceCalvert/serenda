---
id: 0148
slug: ritornello-ending-seam
severity: medium
disposition: open
scope: ritornello
rules: [E003]
blocked_by: []
---

# The bwv1054 ending: A-prime truncation cliff + thin engine close

Repro: `python tools/compose.py --genre bwv1054 --home-key G --seed 42`, read
the last three bars of the `.note` (bars 144-146).

Bob (2026-07-08, ranked problem 4): the motor runs flat-out through bar 144,
is cut mid-sequence with an octave register cliff, and the movement ends with
four slow low notes on a bare octave -- "the piece's thinnest sound as its
last word". The genre demands the ritornello close at full tilt.

Two mechanical causes:

1. The da capo replay truncates at `total_bars - final_cadence.bars`
   (`ritornello/replay.py` via `RitornelloModel.render_body`), a bar boundary
   that falls MID-EPILOG in R5's replay -- the cut is arbitrary relative to
   the limb grammar, hence the cliff.
2. The final close is the shared cadence engine's FINAL-slot template drawn
   at whatever tension the arc gives the last bar; the drawn template renders
   two thin voices in a low register -- correct grammar, wrong rhetoric for a
   concerto tutti close.

Fix direction (design decision, not a patch): align the truncation boundary
to a limb seam (drop whole trailing Epilog cells, not note-tails), and either
force the grande (3-bar) template for this genre's final slot or let the
genre render its own full-register Z close over the engine cadence's
harmonic frame. See docs/Tier3_Design/bwv1054_genre.md S2 (A-prime row).
