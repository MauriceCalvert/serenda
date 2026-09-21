## 2026-09-21 (22:18) — #0404 refuted again: the figure's added tone is not a seventh, and the passing-tone rule is missing

A drain session took #0404 at its new scope (realizer.spun_cell) and #0415 at its spent banner.
Both are LEFT OPEN. Branch s/f0404-figure, tip fac0c53b. No engine behaviour changed.

WHAT WAS MEASURED (tools/probe_skip_chordtone.py, one classifier over both populations)

Bach, preludes slice, 56,948 decided notes, each against the tHarmony span its onset falls in,
classified by the corpus's own tNoteDeco.leap_or_step (mel_doubt abstains):

  leap -> leap  15662/16585  0.944
  step -> leap   7865/8585   0.916
  leap -> step   7292/8466   0.861
  step -> step  15799/23312  0.678
  pooled        46618/56948  0.819

The passing-tone rule, measured: +0.266 between the skip-bounded and the step-bounded class.
tHarmony is fitted to his notes so the pooled share is partly the identifier succeeding, but
the WITHIN-Bach contrast is not circular -- the identifier does not choose which notes a line
leaps into.

Ours, toccata_prelude C/1-3, upper voice against result.plan.harmonic_grid:

  C/1 4/4  leap->leap  32/45  0.711   step->step 155/265 0.585   pooled 220/415 0.530
  C/2 3/4  leap->leap   1/15  0.067   step->step  18/68  0.265   pooled  86/187 0.460
  C/3 6/8  leap->leap 189/230 0.822   step->step   3/7   0.429   pooled 199/245 0.812
  pooled   leap->leap 222/290 0.766   step->step 176/340 0.518   pooled 505/847 0.596

Not uniform: C/3 separates leaps from steps MORE sharply than Bach (+0.393), C/1 half as
sharply (+0.126), C/2 INVERTS the rule (-0.198). C/2's leap n is 15 because a scalar cell has
few leaps -- the share is thin, the sign is not.

THE NEGATIVE RESULT THAT ENDED THE CHANGE

Of the 68 skip-bounded notes that are off the slot's chord, ZERO are a seventh above the slot
root (0/68). By semitone above the root they are {1: 8, 2: 28, 5: 13, 6: 5, 8: 4, 9: 10}. So
#0404 section 3's mechanism -- "a broken chord built upward from the third over a root bass
spells 3-5-7" -- is not the route the extra tone takes. The off-chord SEVENTHS sit in the
step-bounded classes (C/1 step->step 47/110, 0.427, at 10-11 semitones), which is the one class
Bach himself leaves off the chord 32% of the time. No consonance rule removes them without
departing from him.

THE ROOT, AS ARITHMETIC

A GestureCell's intervals are DIATONIC scale steps and the rotation transposes the cell by a
DIATONIC anchor, so moving the cell changes WHICH CHORD its skips spell. Bach re-fits the
arpeggio to the chord; we move the arpeggio and keep its shape. Worked on bar 1 of
toccata_prelude C/2 (3/4, C major, bass C3-E3-G3): the upper voice is E4 F4 G4 E4 F4 A4 C5 |
B4 A4 -- its one skip-bounded note is A4, leapt into from F4 and out of to C5, an F-major
arpeggio sounding over a C harmony. Six of seven degrees sound in the bar. No single note is
wrong; the bar does not project a chord, and that is "nothing lands".

The only levers are (a) screen the drawn cell against the chord it will be spun over
(composition_model/device_schedule_cells -- the figure campaign, where #0513 just landed the
same shape of answer for the cello prelude), or (b) re-fit the cell as it transposes, which the
operator refused on 2026-07-13. #0404's scope line now names (a).

THE DOC DRIFT THAT COST THREE SESSIONS

spun_cell.py's module docstring claimed, from 2026-07-12 until today, that the walk snaps
"every strong onset -- and every note reached or left by a skip" and that it "mirrors
surface.melody_fill._head_positions". Both false. melody_fill still implements the passing-tone
rule; spun_cell lost it the next day when the operator refused re-snapping the figure (option
2: it flattened the subject and collided adjacent notes into a stutter -- reproducible by
arithmetic, offsets 2/4/6/7 snap to 2/4/7/7). The one surviving clause is structurally inert
here: a statement opening is an anchor, an anchor is already a chord tone, and in 3/4 and 3/8
the bar's only accent IS the opening. Docstring repaired, with the numbers.

#0415

Left open, unchanged in substance. Recorded: #0404 arrives at the SAME fork from a different
symptom -- the 2026-08-05 rotation opening and the 2026-07-13 no-re-fit refusal -- so one
ruling on whether a drawn cell may be re-fitted or screened is worth TWO closures.

TWO RULINGS OWED, one question: may a drawn cell be screened at the draw (or re-fitted as it
transposes) against the chord it will be spun over?

Gates: pytest 118 passed over the 15 test modules importing spun_cell; lawcheck exit 0 with
explicit paths; validate 489 findings valid. One piece composed and read. No dance. No finding
created.
