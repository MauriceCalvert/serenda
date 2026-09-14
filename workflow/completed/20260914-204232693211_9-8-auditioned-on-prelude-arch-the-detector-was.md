## 2026-09-14 (20:42) — 9-8 auditioned on prelude_arch; the detector was calling suspensions pedals

The operator ruled the periodic dances unfit to judge on -- "bourree and minuet are
figurative, where we've done very little and the results are childish" -- and the
measurements agree: minuet 24.9% and bourree 24.1% oblique attacks against Bach's 33.3%
and the invention's 38.7%. Bob, reading the bourree blind, had reached the same place
("it ticks"; 15 of 18 bars rhythmically identical). So the 9-8 was auditioned on
prelude_arch, the only genre on the template-final path that is not one of those dances.

4 of 30 prelude_arch seeds draw `final_ninth` (4007, 4011, 4013, 4023), all error-clean.

AND THE AUDITION FOUND A BUG IN CODE ALREADY ON MASTER. The artefact sheet for 4007
labelled the cadence `pedal`, not `suspension`. Two errors, one species:

  * ORDERING -- `_classify` asked "does this note span a harmony change?" before "does it
    resolve?". A suspension straddles a chord change BY DEFINITION, so that test is true
    of every suspension ever written and asking it first labels the whole species pedal.
  * MEMBERSHIP -- chord membership was read at the note's ONSET. A properly-prepared
    suspension is CONSONANT when struck, so the onset chord contains it and it was
    dismissed as an ordinary chord tone. Membership now reads every slot the note SOUNDS
    THROUGH; onset membership survives only where it is the right question, for the
    anticipation's arrival.

Both were masking real output. prelude_arch C/4007 bars 41-42 is a textbook 9-8: A4
prepared a consonant third over F2 (IV), re-struck against G2 (V) as a compound ninth,
resolving down by step to G4 (an octave over the bass), landing E4 over C3, a major
tenth. It now reads `suspension` at bar 41 beat 4, and the two spurious bar-42 pedals
are gone -- the genuine tonic-pedal close still reads pedal.

Two regression guards added, each the case the fix must not break: a suspension that
spans a harmony change is a suspension, and a tone that spans one WITHOUT resolving is
still a pedal, so the fix cannot have simply deleted the pedal. The vocabulary split to
`theory/artefact_vocabulary.py` for M008 (88 statements over the 80 cap).

113 targeted tests green. Both worktrees pruned as instructed (artefact-labels,
ninth-baseline); master = maurice = 56dab9d9 before these two commits.

EAR GATE OPEN: d:\downloads\serenda\ninth_prelude -- 4007 and 4013 carry the 9-8 close
(labelled in the PDF at bar 41 / bar 31), 4006 and 4008 are the plain-tenth controls.
