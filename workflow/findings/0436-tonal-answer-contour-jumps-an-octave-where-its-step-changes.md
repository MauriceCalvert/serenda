---
id: 436
slug: tonal-answer-contour-jumps-an-octave-where-its-step-changes
severity: high
disposition: open
scope: theory.harmony_degrees.answer_pitch_levels
rules: [L025, A007]
blocked_by: []
---

# A tonal answer's contour jumps an octave wherever its transposition step changes

Filed 2026-09-16 by the #0408 session. Every exposition with a TONAL answer sounds an answer whose line is displaced
by an octave from the subject's contour at each note where the tonal step changes, and the countersubject is
transported against a DIFFERENT, continuous answer. It surfaced three ways in one batch: Bob's "the theme's gentle
step down into its long note becomes a drop into the cellar" (G/1005, bar 2), an answer that leaps a ninth where its
subject moves a third (G/1004, bar 2), and invention C/1003's answer falling to G1.

## Problem

`theory.harmony_degrees.answer_pitch_levels` takes each subject note's pitch level and adds the per-note degree delta
`((a_deg - s_deg + 3) % 7) - 3`, which lies in [-3, +3]. A tonal answer shifts each note by a fourth (+3 steps) or a
fifth (+4 steps; `counterpoint.answer.answer_steps`). The wrap turns every +4 into -3, a fourth DOWN, while every +3
stays +3. So wherever the step changes between neighbouring notes, the answer moves 7 steps (an octave) further
than its subject did.

`counterpoint.answer.transport_line`, which moves the countersubject to sound against the answer, applies the steps
unwrapped (`pl + shift - shift0`), and its docstring claims to represent the answer "the way answer_pitch_levels
represents the answer, so the two are consistent". They are not: on one side of each step change the answer the
exposition sounds is an octave away from the answer the countersubject was transported against.

## Evidence

**duetto G/1005, bar 2** (`prize_C_15_23`, subject levels `[0, 1, 0, -1, -2, -2, 3, 0]`, steps `[3, 3, 3, 4, 4, 4,
4, 4]`): the realised answer is `[0, 1, 0, -7, -8, -8, -3, -6]` -- G3 A3 G3 **G2** F#2 F#2 D3 A2 -- where the contour
the countersubject was transported against is `[0, 1, 0, 0, -1, -1, 4, 1]` (G3 A3 G3 G3 F#3 F#3 D4 A3). The subject's
step D5-C5 is sounded as an octave drop.

**duetto G/1004, bar 2** (`prize_C_53_21`): subject G4 C5 E5 (up a fourth, up a third); the answer D4 G4 **A5** (up a
fourth, up a NINTH). After #0408 that piece refuses in the exordium: no octave keeps its counter-subject above an
answer that climbs to A5 inside the harpsichord.

**The whole committed library** (`4-4_1bar_bar_2v`, the 500 listed rows; main checkout
`output\pruned_worktrees\f0408-exordium-crossing\f0408\measure_answer_contour.py` / `.out`): 322 rows have a tonal answer, and **all 322** realise an answer
displaced by an octave from the transported contour somewhere in the line (207 by -7 steps, 115 by +7). Some zigzag
by octaves note to note: `prize_C_14_05`, subject levels `[0, 2, 4, 7, 7, 5, 3, 5]`, sounds `[0, 2, -2, 7, 1, -1, -3,
-1]`.

## Root

The delta is a NEAREST-transposition rule: it picks, per note, whichever of the two octave placements of the new
degree is closer, which is an octave inferred from proximity (L025) rather than from the step the answer actually
takes. For a real answer every step is +4 and every delta -3, so the whole answer moves down a fourth together and the
normalisation `pl - pls[0]` hides it. The tonal mutation mixes +3 and +4, and the wrap splits them.

## What it touches

- Every exposition of a tonal answer: the invention and the duetto (`standard_exposition`), the sinfonia's recipe
  (`three_part_exposition`, though the woven sinfonia does not render it).
- `counterpoint.certify.answer_profile` realises the SAME displaced answer, so the `answer_clean` stamp on the 322 rows
  was judged against it. The interval classes are unchanged by an octave; the register relations are not. A fix
  changes what the gate sees, so re-stamping the frames is the operator's call.
- #0391 (the gate judges the second entry upside down) is in the same function family and may want the same session.
- #0408's exposition seat keeps the counter-subject above whatever answer it is given; it cannot repair the answer.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key G --seed 1005 --no-pdf --out <dir>
```

Read bar 2, track 1 (the answer) against bar 1, track 0 (the subject).

## Fix sketch (not decided)

1. One authority for the answer's contour: the answer's own steps, the ones `transport_line` already applies
   (`subject_pl + step - step0`), not a wrapped per-note delta.
2. Predict per row which answers move and by how much; the answer's opening octave is still `choose_octave`'s stack,
   so a tail that no longer drops an octave will sit an octave higher than today. Check the exposition seat and the
   compass on the tonal rows before composing.
3. Re-run `answer_profile` over the frames: which rows change their stamp.

## Why its own session

It changes the second statement of the subject in 64% of the library's expositions, touches the certification that
selects which subjects are drawn, and needs its own ear A/B.
