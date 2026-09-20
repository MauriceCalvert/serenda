## 2026-09-20 (19:15) — 0426 landed -- an episode rep now realises in the octave its bounds were measured in

`_pl_range_and_octave` returns (pl_lo, pl_hi, octave) and says in its own docstring that a caller
realising pitches from those bounds MUST anchor on that octave. `_compute_pl_range` discards it,
"correct only for callers whose planned octave is always the chosen one". The rep slice was not
such a caller: a rep that hands a line to the other voice -- an exchange rep, or a dominant-prep
rep whose roles swap so the pedal rides the bass -- gets an opening degree whose pitch at the
planned octave falls outside the band, the function re-anchors, and the slice then realised from
the planner's octave anyway. The bounds were applied a whole octave from the frame they describe.

The fix is the one the finding prescribes: carry the chosen octave once on `_RepSlice` and read it
in all four places -- base_pos in the frame, the seated opening octave in the store, the pedal
crossing test in the solve (whose own comment says it reads "the SAME seated anchor the emit path
stores"), and the cross-rep boundary. Nothing downstream can now disagree with the frame.

THE FINDING'S WORKED CASE HAD MOVED, AND THAT NEARLY COST ME THE VERIFICATION. C/1000's prep zone
at bar 34 no longer mismatches -- planned and chosen agree there now -- so my first compose came
back BYTE-IDENTICAL and I nearly shipped a no-op. Instrumenting `_build_rep_slice` was not enough
either: it runs for every rep, and a mismatch there says nothing about whether the rep was realised
by the transform path, which is the only path that reads this anchor (the certified carriers take
their register elsewhere). Instrumenting the STORE is the honest probe, and a 40-seed sweep
(invention C/G/Am/Dm x 1000-1009) found exactly 2 seeds that reach it: Am/1003 and Am/1006, once
each. The other 38 are byte-identical by construction and C/1000 was diffed to confirm it.

Both are the symptom, and both are corrected:

  Am/1003 bar 12 soprano   A3 G3 A3 (57, 55, 57)  ->  A4 G4 A4 (69, 67, 69)
  Am/1006 bar 22 bass      A2 D3 A2 (45, 50, 45)  ->  A3 D4 A3 (57, 62, 57)

The soprano's band there is (61, 75), so A3 was four semitones under its floor. Am/1003 also LOSES
a warning as a consequence -- `bar 12: chord_not_stated -- the VII of A minor plans D G B, but G
never sounds` -- because the re-anchored line sounds the G. No fault is gained in either piece.

NOT FIXED, AND SAID PLAINLY. Both pieces still carry one pre-existing `unwarranted_chromatic`
error in other bars (Am/1003 bar 35, the close's G#3 in a iv slot -- #0406's class, blocked on
#0425; Am/1006 bar 2, an A#4 in the tonic slot). Under E010 neither is audition-fit, so there was
no error-clean piece to give Bob and this change was judged on the register measurement and the
fault diff instead. `render_free_tail_prep` still calls `_compute_pl_range` and carries the same
latent assumption; no case was measured for it, so it was left alone rather than widened into on
a guess.

One M008 consequence: `render_repetition_frame` went one statement over the cap with the two new
`_RepSlice` fields, so the single-use `_rep_transforms` helper is inlined at its one call site.
