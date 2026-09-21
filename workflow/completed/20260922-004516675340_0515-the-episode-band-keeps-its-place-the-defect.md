## 2026-09-22 (00:45) — #0515: the episode band keeps its place -- the defect was re-centring, and the fix cost nothing

The coordinator caught that my own table held a halving I had not acted on: the band left where it
is measures 20% of episode notes outside, the same width re-centred on a chord root measures 40%.
I had listed two subtractive ways out and shipped neither. Both were wrong.

WHAT THE CARRY IS CONTRACTED TO DO. episode_band_seats_test.py encodes exactly two things: the
window keeps the band's WIDTH, and the seat is a chord ROOT (one seat space with the entry span,
or the ledger's reach row measures a change of anchor convention instead of a register move).
Neither encodes the CENTRING. The centring was never a contract -- only how band_seats happened to
construct the window.

IS THE 20% REALISABLE? YES, and it surrenders neither contract. band_seats now octave-shifts the
band onto each root instead of re-centring it there, so at the anchor octave the window IS the
band. That is entry_line_seats.line_seats' own construction: a line's true extent sits
asymmetrically around its root, the seat states WHICH octave and the window states what sounds
there. Asymmetry about the seat is the entry's normal case.

Invention C/1000, episode bars 4-6, band v0=(62,74): claimed (54,66) before, (62,74) after, on a
chord root either way. The old claim sat eight semitones below the band's centre and did not reach
its upper half, while render_grids_register and render_seams seated into the band the whole time.

MEASURED. Five inventions, 74 episode-voices: episode notes outside the plan's own window
40% -> 29%. All five .note files BYTE-IDENTICAL to master -- the imitative register plan is dark,
so the plan got honest and no note moved. Composes error-clean (0 errors, all five). Targeted
tests green WITHOUT amendment, which is the point: the change is inside what the tests allowed.
Scope: _body_floor reads the solved window lows and stamps the retrieved final (#0417); the
windows did move (v1 bar 4: (43,53) -> (48,58)) and the minimum did not change on these five, so
the path is real and not proven inert in general.

THE LADDER GAINS ROWS AND THAT IS CORRECT. C/1000 4 -> 5 violations, the set's boundary reach rows
11 -> 14. A reach row is |after.target - before.target|; the new bar-4 row is bar 3's seat 60
against the episode's 72. The old plan showed 60 -> 60 and no row because it claimed a window
nothing used -- it hid a real register move by mis-seating the span. #0515's own text already
blessed this: "that is #0466's lurch, now reported by the plan instead of hidden by it."

TWO PREDICTIONS REFUTED ON THE WAY, both recorded rather than tuned away. (1) I predicted a
band-centred seat would multiply the seam rows; it reduces them (11 -> 8), so "the seam would
break" is not a defence and I did not offer it. (2) I predicted the window fix would reach 20%;
it reaches 29%. The residual is the DP choosing a different octave from _compute_register.
Converting the home through the band's centre offset (line_home_seat -- this finding's own
original item 2) was built, measured a NO-OP (29% and the same 14 rows: the offset is under 6
semitones, the candidates are 12 apart, the continuity edge decides the octave) and REVERTED
rather than kept with a false docstring.

OWED TO THE OPERATOR: closing the last 9 points means pinning the episode to its band's octave,
which hands the DP's octave choice to episode_planner_register._compute_register -- the second arc
interpolation the register authority exists to REPLACE. That is S3's design question, not a defect.
