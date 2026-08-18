## 2026-08-18 (09:13) — Rhythm draws from the corpus mix + direction-balanced head pool

Second-audition follow-up ("much better but heads are all similarly descending and tails
are all scalar runs with no rhythmic variety"). Both defects measured, diagnosed and fixed
(doc S11.11):

1. RHYTHM MONOCULTURE (14 distinct subject rhythms in 34 demos, all 16th-dominated): the
   per-cell movement rewards monetise "attack everywhere"; rhythm had no other owner. The
   old SG never let the solver choose rhythm; S3 sanctions rhythm as a selection input.
   Built: counterpoint/rhythm_draw.py (durations drawn per note from the measured corpus
   note-value mix CORPUS_NOTE_VALUE_SHARE, D018, restricted to the window),
   counterpoint/law_rhythm.py (pin the drawn pattern on the subject tail / whole CS), and
   solve.solve_drawn -- the production fill: one maximised pitch solve per corpus-rhythm
   draw. fill_library/bridge rewired (rng threaded). solve_best kept as the free-rhythm
   diagnostic front. Legality untouched; conformance verbatim.

2. DESCENDING-HEAD SKEW (full run 22 rising/11 falling but the prize-heavy audition set
   was 8/12 falling): the memorability score is direction-symmetric, the INVERTIBILITY
   CORRIDOR is not -- a rising pinned head drags the octave-capped, non-crossing CS
   upward through the banned parallel-3rd/6th families, so all-three survivors skew
   descending (partly music-true). head_pool now alternates net-ascending/net-descending
   picks per note count so the pool always OFFERS balance. (Also verified: demos all
   opening on C4 is the demo writer's opening_octave=4 realisation, not solver register.)

Confirming sweep (1-bar, both modes): 400 pairs, 355 invertible, 344 @twelfth, 24
stretto, 21 PRIZES, <2 min total (pinned attacks shrink the search; was ~9 min). Demo
measurements: head directions 19 rising / 13 falling; 29 distinct subject rhythms of 32;
duration mix 186x1/16, 83x1/8, 37x1/4, 4x3/16 -- tracks the corpus shape. 46 targeted
tests green. Audition set REPLACED in d:\downloads: 12 files, 7 rising / 5 falling,
ranked + prizes, both modes. NOT committed -- awaiting operator ear + approval.
