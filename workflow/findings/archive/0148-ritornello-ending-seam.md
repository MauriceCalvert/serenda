---
id: 0148
slug: ritornello-ending-seam
severity: medium
disposition: implemented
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

## Resolution

Chosen route: the cadence-template route (the finding's first option and the
cleaner design). Both mechanical causes are fixed by ONE decision -- pinning
the grand 3-bar close:

1. **`RitornelloModel.plan_spine` PINS `cadenza_grande`** via a new
   `force_template` parameter threaded through
   `cadence_planner.build_cadence_spec` -> `cadence_policy_select.realise`
   (`realise` asserts the pinned template is a legal final-PAC candidate for
   the slot/type/metre/mode, so a model can never smuggle in a template the
   policy would not itself draw). The concerto tutti now closes on the broad
   6-5-4-3-2-1 grand descent over a grounded bass -- the operator's catalogued
   grand final flourish -- instead of the seed-drawn thin 2-bar do-ti-do turn.
   The grid builder already had a `cadence.bars == 3` grande branch (IV|ii, V,
   I) and `_octaves_for` already special-cased the grande, so no new renderer
   was needed.
2. **The da-capo truncation is now an explicit limb-seam drop.**
   `RitornelloModel._truncation_seam` computes the boundary as
   `(total_bars - final.bars)` bars and asserts it is a limb seam (bar-aligned;
   no earlier than R5's replayed start). Because the grand close spans 3 bars
   and R5's Epilog always trails >= 3 bar-long cells, the cut lands cleanly
   after R5's replayed Y and drops its own P/K+Z close cells. `replay.truncated_at`
   now DROPS whole cells and asserts no note-tail straddles the seam (the
   former clip-a-crossing-note behaviour is gone), so a mid-cell cut can never
   silently orphan a figure again.

Repro after (`python tools/compose.py --genre bwv1054 --home-key G --seed 42`,
deterministic / byte-identical across runs): bar 143 (R5's replayed Y) runs
full-tilt 16ths up to B5/A5/G5, then bars 144-146 are the grand descent
E4-D4-C4-B3-A3-G3 (degrees 6-5-4-3-2-1) over a 4-3-2-5-1 bass, the tonic
landing a full bar. The mid-Epilog register cliff (the orphaned P-cell
octave-drop) is gone.

Residual ear-question (operator gate): the grande's own P3 design floors the
descent low, so the tonic lands at G3/G2 (a grounded low-mid octave) rather
than a high ringing summit. This removes the arbitrary cliff and gives a
grand, unbroken close, but a listener wanting the summit-height full-tilt
close instead would need either the ritornello's final-bar arc register lifted
or the second fix route (the genre rendering its own full-register K-climb +
Z-landing over the engine frame) -- both larger, out of this minimal-blast-radius
fix and deferred pending audition.

Tests: `tests/ritornello_ending_test.py` (9 checks, E004/E007 -- the pinned
grande, the seam invariant, the grand-descent + no-cliff fingerprints, each
paired with a fixture it rejects: a straddling note, an over-long close, an
illegal forced template, the thin turn, an orphaned 16th).

Files: src/grammar/verbs/ritornello/model.py, src/grammar/replay.py,
src/cadence/cadence_policy_select.py, src/planner/cadence_planner.py,
tests/ritornello_ending_test.py; docs/Tier3_Design/bwv1054_genre.md (S4/S6/S8
+ A-prime row).
