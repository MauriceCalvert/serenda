## 2026-09-20 (18:49) — 0480 landed by cherry-pick -- the speller fix, and what the unblocked piece then showed

#0480 was fixed on `s/prelude-voices` on 2026-09-18 and never integrated, because that branch
carries the large `nvoice_corpus` refactor beside it and is 48 commits behind. The fix itself
is three source files and one test, so it was CHERRY-PICKED alone rather than rebasing another
session's in-flight branch. The prelude-voices branch keeps its copy; git absorbs the duplicate
when it rebases.

The root is the one that commit named, and it is not this finding's original suspicion.
`realize_degree.degree_in_key` tested "natural or raised" degree by degree in ONE loop, so a
raised lower degree won wherever two naturals sit a semitone apart -- F in C read as a raised E
(degree 3, spelled E#), and G# in a D#-named key area as a raised F## the speller refuses.
`theory.grid_harmony.degree_of_pc` is now the single definition: the natural reading is tried
across the WHOLE scale before any raised one, and it asserts rather than defaulting.

Verified against master's own code, in this worktree, before and after:

  prelude klage/1001 (the repro)  refused at ENGRAVE  ->  41 bars, 259 notes, 0 errors
  prelude 34                      23 bars, 536 notes  ->  byte-identical .note
  invention Dm/1000               37 bars, 535 notes  ->  byte-identical .note

A caught trap worth recording: `git checkout HEAD -- <path>` writes the INDEX as well as the
working tree, so it silently clobbered the staged cherry-pick and my first "byte-identical"
result was master against master. `git checkout -- <path>` restores from the index; the two are
not symmetric. Re-applied from the commit and re-ran.

THEN BOB READ THE PIECE THE FIX UNBLOCKED, and refused it -- which is worth more than the fix.
His single biggest obstacle is the FIGURE: the trace names it `alternation 16th cell (-7, 7, -7)`,
an OCTAVE displacement on a sixteenth, and it runs on every beat of thirty-nine of forty-one bars.
"It manufactures a four-octave range out of a melody that lives in a fifth" -- every pitch above
the band is a flick, and the notes that sound long sit inside about D#4-D5. Worse, and checkable
in code: the snap gives the consonance to the sixteenth and the friction to the long note, so at
bar 31 the consonant third over the D2 pedal is the flick while a fourth is what sustains, and the
4-3 "resolves before it happens".

I checked whether that is the affect or the cell: klage seed 1002 draws an even-8th shape, 22 bars,
0 errors and 0 warnings, no snap. So it is the alternation cell, not klage. Filed as #0508 with
both pieces and the three candidate sites (the mined cell, the one-shape-for-the-whole-piece draw,
or the realiser putting the length on the wrong member).

The piece's 14 warnings are all one class, `chord_not_stated`, which is #0467's, and it ends on a
bare octave -- which is NOT per se a fault, since #0399's own calibration found unison/octave is
87.5% of Bach's two-voice final upper pitches. Bob's objection is that it is the fortieth
consecutive octave, which is #0508 again.
