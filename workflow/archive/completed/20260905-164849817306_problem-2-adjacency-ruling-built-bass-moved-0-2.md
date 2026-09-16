## 2026-09-05 (16:48) — Problem 2 adjacency ruling built; bass moved 0-2 semitones - HARD STOP

Built the Problem-2 ruling exactly as specced, in the episode solver's neighbour model.

WHAT WAS BUILT
`episode.solver_path._adjacent_neighbours`: per grid position, among the frozen neighbours flagged
above take the one whose realised level (pl + reg_off) is lowest, among those flagged below the
highest. The three REGISTER facts -- the soft spacing cost, the HC2 hard spacing ceiling and the
voice-crossing cost -- are gated on that; every PITCH-CLASS fact keeps the full fold. Ties take the
earlier tuple position. No configured value touched: the critical / tight / ideal / wide bands, the
ceiling and the crossing weights are as they were. Docstrings in solver_path, solver_types_data and
canon_bass corrected in the same edit.

FIXTURES (tests/episode_solver_test.py)
CheckAdjacentNeighbourSelection -- the selection rule, including the crossing case (adjacency follows
the realised levels) and the tie. CheckRegisterFactsUseTheAdjacentNeighbourOnly -- two neighbours
above a tenth apart: the far one charges no spacing (moving it from 19 to 21 steps changes nothing)
and vetoes no ceiling (a line 25-27 steps under it solves), with the control that the same voice
ALONE still vetoes, plus the guard that one neighbour on each side keeps both charged. Verified
falsifiable: 7 of the new checks fail with the adjacency flags forced all-True.

VERIFIED
Six canon genres, --home-key C --seed 1000, all 0 errors. canon_third / canon_fifth / canon_contrary
byte-identical .note. On the three accompanied genres the strict PAIR is byte-identical; only the
bass track moves. 417 targeted tests pass (episode_*, solver_cost_equivalence, gait, canon_*,
counterpoint_solver_port). No new lawcheck violation; the one L028 hit in solver_path.py is the
pre-existing (up_d - lo_d) % 7 site, present at HEAD. validate.py OK (347 findings).

BASELINE NOTE
d:\downloads\serenda\canon_breathing\gate is NOT a valid baseline -- canon_admit.py, canon_engine.py,
canon_image.py and canon_compass.py were edited after that run and canon_fifth_accompanied's draw
stream differs because of it. The baseline used is the same working tree with _adjacent_neighbours
forced all-True (d:\downloads\serenda\canon_breathing\p2base); the change run is p2adj.

THE PREDICTION IS NOT MET -- HARD STOP, no second fix attempted
Predicted distinct pitches 6 -> 10-12 and span 6-12 -> 15-20 semitones. Body window,
tools/canon_measure.py: canon_engine 5 -> 6 distinct, 6 -> 8 st; canon_fifth_accompanied 7 -> 7,
11 -> 11; canon_contrary_accompanied 8 -> 7, 12 -> 10 (NARROWER).

AND THE PROBE THAT MOTIVATED THE RULING DOES NOT REPRODUCE
Recomputing the spacing cost each chosen path pays per canonic voice, in the solver's diatonic-step
frame with solver_config.yaml's bands: the far voice charges 53 % (canon_engine 176 lower / 198
upper), 28 % (fifth 237 / 91) and 35 % (contrary 292 / 158) -- not the 95-96 % the ruling measured.
And the distribution is the other way round: 16 of 43 bass notes (22/43, 42/97) sit 4-6 diatonic
steps under the ADJACENT voice, in the tight or critical band, paying 10-45 apiece. The bass is not
held at a fixed offset by a far well pulling it up; it is held ABOVE its own free zone, paying its
neighbour's own cost to stay. Releasing the far voice removes cost the path was paying, not the term
that selects it (canon_engine: adjacent-voice cost 176 -> 154, notes in the ideal 7-14 band 27 -> 30).

WHAT DECIDES IT, READ FROM THE CODE
canon_bass_plan.mixed_grid gives half the bass's notes a figure_target, pulled at figure_target_cost
= 5.0 per diatonic step -- above every spacing band. _root_pos seats each statement's root in the
octave NEAREST the lower strict voice less an octave, i.e. at 7 steps, the top edge of the free band;
the subject's rising contour then carries the statement above it. The running units carry no figure
target and are pulled by contour_cost_per_step = 1.5 toward an arch over the whole compass, also
upward. Neither is a register fact, so the ruling could not reach either.

Three probes have now named three terms -- the pitch-level BOUND (Stop 1), the spacing COST (Stop 3),
the FIGURE TARGET and its octave-nearest seat (Stop 4) -- and only the third survives a
remove-the-term test.

DOCS UPDATED IN THE SAME CHANGE
canon_engine.md (5.1 fold statement, 11.1 bass bullet, 11.6 attractor + a semitone/step units
correction, 11.9 scope stamp, and a new 11.10 as-built); canon_breathing_solution.md (Stop 1 and
Stop 3 superseded in place, section 8's "not a weight" distinction, section 9's checklist widened to
the solver docs, and Stop 4 appended); canon_breathing_brief.md item 3; episode_solver.md (HC2 row, a
new 5.10a, the module map, the diatonic-steps unit); nvoice_readiness.md R5.1; nvoice_checker_rules.md
section 3 terminology guard; finding #0349 Update 2026-09-05.

OPEN FOR THE OPERATOR
1. keep or revert the change (it is not byte-neutral this time: it changes three pieces);
2. no ear has heard any of the three;
3. the remedy the measurement points at is the octave-nearest SEAT, which is section 7's parked
   register-authority work;
4. dropping HC2 against the non-adjacent voice has no downstream net -- there is no spacing checker
   (piece_checker_geometry, removed by operator ruling 2026-07-11) -- so a widened bass-to-top-voice
   gap is ear-gated only.
