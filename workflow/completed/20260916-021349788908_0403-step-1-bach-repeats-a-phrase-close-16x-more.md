## 2026-09-16 (02:13) — #0403 step 1: Bach repeats a phrase close 16x more than the engine -- the premise is refuted and the defect is rhythmic sameness

Measured Bach before designing anything, with predictions written first. P4, the
falsifier, fired: the finding's premise is wrong.

POPULATION. Bach: 82 two-actuator barred movements over sarabande, gigue, allemande,
courante, bourree and gavotte; 23 excluded and named for stating no usable metre. There
is no minuet in the corpus at all. Generated: ten sarabandes in Am, seeds 1000-1009, all
composing with 0 errors.

THE HAZARD WAS REAL AND WAS HANDLED. A baroque dance is binary with literal repeats, so
an expanded performance would have made every section a "repeat" and swamped the count.
Section collapse fired on the BWV 806-811 suite movements (48 -> 24 bars and similar) and
on several gigues and courantes; the allemandes and most courantes did not collapse, so
those files are not expanded. Without the collapse the measurement would have counted
repeat barlines.

THE RESULT. Bach has an exact 2-bar repeat in both voices in 51.2% of movements, mean
11.35 per movement. The engine: 20% of movements, mean 0.20. Bach repeats exact two-bar
material about SIXTEEN TIMES more often per movement than the engine does. P1 predicted
under 20% of Bach movements and P2 under 0.5 per movement; both failed, P2 by a factor of
23. So "a phrase close is replayed note for note" is not a divergence from Bach -- it is
something Bach does far more than we do. Seed 1003, the piece the finding was filed from,
is an outlier: one of ten.

P3 HELD, and is worth keeping: 75.5% of Bach's exact repeats sit at a multiple of 4 bars,
with masses at 8, 12, 16, 24, 32, 48 and 52. When he repeats two bars he repeats them
structurally.

THE REAL DIVERGENCE IS THE MIRROR IMAGE. rhythm_only -- both voices attacking in the same
places across two bars, with different pitches -- is 41.42% of the engine's window pairs
against Bach's 2.62%, 2072 of 5003. It was 12.11% on seed 1003 alone and rose with the
population, so it is a trait, not a piece. That is exactly what build_spans predicts: one
cadence cell, one primary and one secondary statement cell, one rhythm plan, drawn once
per piece and stamped on every span. The finding's TITLE is literally right -- every span
closes on the same cell -- but the cell is a RHYTHM and the fault is rhythmic sameness.

AND IT CORRECTS ME. Earlier today I traced the arch and recorded that the finding's
step-2 lever was "refuted for the half that matters", because a per-span variant draw
cannot move the closing PITCH. The mechanics stand but the conclusion does not: the
measurement says pitch is not the defect. A per-span draw moves cadence_rank, motif_rank,
secondary_rank and rhythm_plan_rank -- precisely the attack placements that are 16x too
uniform. The lever is well aimed for the opposite reason to the one the finding gives.
That correction is written into the finding beside the paragraph it corrects.

CAVEATS, not buried: rhythm_only measures attack placement, not rhythmic interest; the
engine's 2 exact repeats are far too few to judge alignment; only the sarabande was
generated though the periodic model is shared; Bach's movements are longer (19-169 bars
against 21-43), which the pair shares normalise but which still gives him more room.

Next, before any code: predict two-sided what a per-span draw does to rhythm_only -- it
must fall toward 2.62% WITHOUT driving exact repeats to zero, since Bach repeats more than
we do -- then make it, then re-measure with the same script.
