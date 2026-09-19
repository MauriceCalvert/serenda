## 2026-09-19 (19:17) — Cello close: the last bar is ONE event -- the chord the model had promoted and nobody emitted

Two blind readers, one per error-clean piece, put the same fault FIRST on both: *"the piece does not
cadence -- it runs off the edge of the page on an unaccented semiquaver"* and *"the final tonic is a
crotchet on beat 3, metrically weak and rhythmically short, so the piece is truncated rather than
concluded"*. This is that fault. Design: cello_prelude.md S16.

**The model data already said so and nothing read it.** Both models' last close row reads
`figure_class: held, onsets: 1, multistops: 1, modal_ioi: null` -- the final bar is not a figure at all
but ONE event, a chord, on the downbeat. Ours was four more semiquavers. And the chord itself was
promoted at `close.final_chord`, read into `PlanClose.final_intervals` and printed in the trace on every
compose -- never emitted. Its shape is the same in 5 of 5 preludes that write one: the tonic at its
lowest seat, the fifth, the third an octave up, and the ROOT TWO OCTAVES ABOVE the bass. 1007 [16, 24]
(the fifth omitted), 1008 [7, 15, 24], 1009/1010/1011 [7, 16, 24].

**Built:** the line is drawn for bars 1..N-1 and bar N is STATED (`solo_line_close.final_sonority`).
Each interval is seated on the bar's OWN chord rather than added as a semitone count, so a piece whose
mode differs from its model's ends on its own triad (the mined 16 is a major third plus an octave, 15 its
minor; the snap is provably unambiguous for a triad). ONE onset, every member a whole bar long -- the
mine's own reading, and the engine's invariant: `theory.voice_line` refuses a staggered roll as a partial
overlap (D008), while a co-onset equal-duration group IS a chord whose lowest member every line reader
takes as the line. So the piece's melodic last note is the tonic at its lowest seat, held a whole bar.
R3's "rolled" is how a cellist sounds it, not what the plan states. `_final` no longer lands the chain on
a pitch: the last drawn cell may end anywhere the FAMILY can seam onto the chord's lowest note from, so
the chain ends by REACHING the chord as every window reaches the next.

Outcome: 1007 model in C ends C2+E3+C4; 1009 model in C ends C2+G2+E3+C4, identical in shape to Bach's
own 1009; in F, F2+C3+A3+F4. Seven of seven seeds compose, five error-clean (1001 joins them). The gate
is 5 red before and the SAME 5 after -- nothing new went red -- and
`check_a_seed_no_line_joins_is_rare_and_says_so[1009-F]` improved again, 95 -> 78 of 200 (master 182).

**The ARRIVAL: measured 2 of 2, built, REFUTED, reverted.** Bob's surviving fault was that the chord's
top voice arrives from nowhere -- motion ends on B2 under a C4 chord. The corpus agrees: 1007's
penultimate bar tops at F#4 under a G4 chord (a semitone) and 1009's tops at the C4 its chord ends on
(unison). So the last drawn bar's roof was pinned to the chord's top or the semitone below. It composed,
and it was wrong twice: seed 1001 went from error-clean to refusing at bar 86 (pinning that roof forces a
band the chain cannot fill -- S14.7.2's squeeze, cured only by the unbuilt upper-strand clock), and it
pulled the END OF THE PIECE DOWN, seed 1002's penultimate bar peaking at C4 where it had peaked at G4.

The cause is upstream and is the real finding: **Bach's final chord tops out 0 to 8 semitones BELOW his
apex in all six preludes (+0, -5, -7, -2, -3); ours sits TWELVE below.** The chord is built exactly as
his (anchor + 24) -- it is the APEX that is too high, because `apex_seat` transposes the model's apex by
pitch class into a +/-6 band and 1007's G4 in G becomes C5 in C. So the piece climbs to a peak an octave
above where it lands, and Bob heard exactly that: *"the climax and the ending are not connected to each
other"*. Next work, with a measured band: 0 to -8, never -12.

**Two of Bob's close faults are REFUTED by the corpus**, recorded so they are not re-raised. "No
rhythmic broadening into the cadence": Bach does not brake either -- 1007's penultimate bar runs 16
onsets at 1/16 and 1009's 11, straight into the chord. "The chord has no fifth": 1007's own is
G2+B3+G4, root-third-root, and the omission is promoted and sourced.

His remaining faults are not the close: thirty bars with no register event (the arch, R9, unbuilt), the
second strand switching off where the gap band is narrow, and #0489's literal repeats.

Delivered `d:\downloads\serenda\cello_close` -- seeds 1002 and 1001, both error-clean, `--tempo 59
--target vpo`. One rendering each, no before-version (his ruling of 2026-09-19).
