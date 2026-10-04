## 2026-10-04 (17:51) — trio_continuo TC4: touching src/episode solver_path (two additive keywords) -- notice to nvoice-remaining

trio_continuo TC4 (lane: s/recorder-loudness) is about to touch src/episode/solver_path.py and the
CounterpointSolver protocol (src/counterpoint_solver.py), additively:

1. a single-line solve keyword `beat_octaves` (one flag per grid position: a beat whose previous beat is two
   positions back) charging the existing `beat_octave_cost` (W4) where the solved line and a frozen neighbour sound an
   octave/unison on consecutive beats with a voice moved -- the walking bass's beat-to-beat octaves with the bass
   recorder Bob named (C 4 bars 8-9, 37);
2. the soft last knot's window honours `forbidden_degrees` (today only free positions do) -- the seam knots' false
   relations (trio_continuo.md S9.2 root 3).

Both are None/off for every caller but the accompany stage: every other solve is byte-identical. No change to the
weave, the episode exchange, or any planner. Parallel session nvoice-remaining (designing around src/weave and
src/episode): this touches only the two keyword sites in `_find_path` / `solve_episode_voice` and the protocol's
signature, nothing you read for Fortspinnung.
