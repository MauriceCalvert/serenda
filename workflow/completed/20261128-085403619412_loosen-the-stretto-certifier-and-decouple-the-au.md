## 2026-11-28 (08:54) — Loosen the stretto certifier and decouple the audition from certified devices

The generator is the judge of the devices. Three loosenings so the grail search finds subjects:
- The stretto certifier costs a perfect fourth or fifth on a strong beat instead of rejecting the offset; tritones, other strong-beat dissonances, parallel perfect intervals and the lockstep ban still reject.
- The audition no longer prunes certified devices: strict_result checks only the countersubject shape; the shaped-ending rule is gone; stretto sections exempt the entry and tail bars from the one-note-bar rule (no_single_note_inner_bars).
- Grail on 4/4 one bar, 16 seeds: stretto certified 6% -> 20% of pairs, mirror 25% -> 36%; 9 pairs, 6 subjects pass (10 without --tenth).
Open: natural minor everywhere (A minor demos may carry F# and G#), countersubject variety.
Tests: tests/subject_generator, subject_dcp_{plumbing,bridge,provenance}, solve_complex: 155 passed.
