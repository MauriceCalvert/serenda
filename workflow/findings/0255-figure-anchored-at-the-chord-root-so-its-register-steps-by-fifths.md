---
id: 0255
slug: figure-anchored-at-the-chord-root-so-its-register-steps-by-fifths
severity: high
disposition: open
scope: src/figuration/figuration_spun_seat.py, src/figuration/figuration_spun_cell.py, src/figuration/_skeleton.py
rules: [E003, E007]
blocked_by: []
---

# The running figure is anchored at the chord ROOT, so its register steps by the harmony's own fifths — a median 5.00 semitones a bar against Bach's 2.46, and no register target can touch it

Filed 2026-08-02 out of the #0229 trajectory build, which measured the ceiling of the register
mechanism and found the residue. This is that residue, stated as its own defect because it is a
different mechanism from anything #0229, #0244, #0246 or #0207 names.

## The corpus fact

Measured on `canonical.db`, the 49 WTC preludes (BWV 846-893, ordinal 1), against 35
`prelude_fortspinnung` / `wtc_prelude` pieces (6 keys x 3 seeds, `--bars 30`). One statistic,
one rule for both: for every part, every adjacent bar pair where that part carries >= 6 notes on
BOTH sides, the change in the bar's mean MIDI — "how far the running figure's register moved
from one bar to the next".

| | Bach | ours |
|---|---|---|
| median \|delta register\| per bar | **2.46 st** | **4.06 st** |
| mean \|delta\| | 3.26 | 4.45 |
| P(octave event, k != 0) | 0.148 | 0.279 |
| octave-event balance | -1: .071 / +1: .077 | **-1: .172 / +1: .104** |
| median within-octave residual \|r\| | 2.25 | 3.31 |
| sd of the per-bar centre | 3.85 | 3.62 |
| reach of the per-bar centre | 12.93 | 13.01 |
| lag-1 autocorrelation of the delta | -0.14 | -0.55 |

Read the last three rows first, because they close a question that has cost five refused cuts:
**the BAND is already right.** Our figure uses the same register width as Bach's, to a fraction
of a semitone. Height was never the defect — which is why the planning floor, the span-centred
target and raising `FIGURATION_LOWER_TARGET_MIDI` all measured clean and were all refused by the
ear. They were answering a question that was never asked.

What is wrong is that the register moves nearly twice as far per bar, reverses direction on 75%
of steps against Bach's 53%, and drifts DOWN (its octave events are 1.65:1 downward where Bach's
are symmetric).

## The cause, traced

`figuration_spun_seat._bar_bases` seats the bar's figure at the CHORD ROOT
(`voice_base_pos` -> `octave * 7 + root_degree - 1`) and the cell is tiled from there. So the
figure's register is the root's register, and over a descending-fifths sequence the root moves by
a fourth or a fifth every bar. Measured on the seat itself — 874 spun bars over 36 pieces, using
the engine's own seat window and octave enumeration:

    rule                              median|d|  mean|d|  P(octave event)  home spread
    argmin to a constant (shipped)         5.00     5.14            0.329         4.85
    planned trajectory, leash +-7          5.00     5.02            0.314         4.95
    planned trajectory, leash +-12         5.00     4.68            0.286         5.75
    OPTIMAL, global lookahead, NO leash    5.00     5.27            0.176         7.93
    Bach WTC preludes                      2.46     3.26            0.148            -

**The median is 5.00 semitones at every setting and under the global optimum**, because 5
semitones IS the falling-fifths root motion. The seat is also the JAGGEDEST layer in the chain:
its own root moves a median 5.00 where the emitted bar mean moves 4.62, so the cell rotation and
the rosalia partly DAMP the seat rather than causing the problem.

And in every row `P(|d| >= 7)` equals `P(octave event)` exactly. The seat has two gears and
nothing between them: it steps inside its octave, or it jumps a whole one.

## Why this is not #0229, #0244 or #0246

Those three converge on a per-bar register TRAJECTORY, which was built (see #0229's resolution).
A trajectory chooses the seat's OCTAVE and nothing else, so its whole reachable range is the
`12*k` term. The table above is the ceiling of that lever with perfect lookahead and no
constraint at all: it can halve the octave-event rate, and only by letting the register wander
7.93 semitones from its home against the argmin's 4.85 — which is the span-centred seat Bob
refused twice ("the section has no foundation"), reached from a different direction.

The `r` term — 3.31 st against Bach's 2.25 — is not a small remainder. At the seat it is the
whole story, and no target owns it.

## What Bach does instead

Bach's running figure is a CHORD VOICING held by voice-leading: over a falling-fifth root motion
the chord changes but the voicing keeps a common tone and moves the rest by step, so the bar's
register moves ~2 semitones. Ours transposes an invariant cell bodily with the root. That is the
difference between 2.46 and 5.00, and it is a change to what the cell is anchored ON, not to
where the anchor sits.

`figuration_spun_cell.rotation_anchors` is the nearest existing machinery — it already ranks
chord-tone anchors rather than forcing the root — so the question is whether the seat can hand
the cell a voice-led anchor instead of the root's own octave.

## Reject fixture (E007)

The falsifiable property is the statistic above, and it fails on master by construction: over the
36-piece sweep the median per-bar register move of the FIGURE part must come down from 4.06
toward Bach's 2.46, and the octave-event balance must stop being 1.65:1 downward. Both are read
off the emitted `.note` with no reference to the plan, and both are measured today, so the gate
is a number and not an opinion.

The measuring scripts used here are throwaway; the statistic belongs in
`src/scorer/` beside `tension_measure` (#0207 phase 1) if this is built, for the same reason
that finding gives — a generation change wants a measurement that existed first.

## Acceptance

Ear (E003). Every previous attempt in this space passed its metrics and was refused by Bob, so a
metric alone settles nothing here; the metric's job is only to tell the operator whether the
mechanism did what it claimed before the ear is asked.
