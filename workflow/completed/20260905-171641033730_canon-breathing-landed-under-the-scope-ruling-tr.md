## 2026-09-05 (17:16) — Canon breathing landed under the scope ruling: travel and bass trajectory dropped, bodies back to 8 bars

Landing session (worktree s/canon-breathing). Operator ruling 2026-09-05: "the canon journey was too
ambitious -- discard the hard parts". Implemented my recommendation: cut the AMBITION, not the rows.

LANDED (the breathing build of 2026-09-05, as the implementing sessions left it, minus the parts below):
 - Stage 0: canon_metrics_rhythm + tools/mine_canon_rhythm.py -> data/mined/_corpus/canon_rhythm.yaml.
 - Stage A1/A2: the seven engine genres draw a COMPOSED product-A subject (intricacy: solo) with its
   window, breath, rest and close drawn from the mined canon table (subject_rhythm_source: canon);
   WeaveLine.sounding carries the rest through slice/transport/mint.
 - Stage B: the INFERRED harmonic grid at the beat (canon_grid_infer, theory/harmony_infer), the pair
   solved ONCE at plan time (FormalPlan.canon), the free bass solved and SPELLED against the grid.
 - Stage C: sequenced cells (canon_vocab_seq, family `seq`).
 - P3: lazy exact candidate ordering + mint cache + indexed soft counts (node cost back to ~100 ms).
 - #0354: keyboard canons seated by their own map (gate = instrument compass, seat = anchor
   transported by the map); canon_third_accompanied composes in 5 s (it never completed before).
 - Adjacency rule for register facts in the episode solver (spacing, ceiling, crossing measured against
   the ADJACENT neighbour only; pitch-class facts keep the full fold) -- design-correct, kept.

DROPPED by ruling (this session's edits):
 - Harmonic travel: canon_grid_applied.py deleted (built, measured to declare ZERO applied dominants on
   a pair that sounds the whole key); infer_grid no longer takes a journey; the dead, unwired
   canon_grid_admit.py / canon_grid_choose.py deleted with it. The grid stays in the home key.
 - The bass register trajectory: the two inert Problem-2 changes reverted -- the compass-wide solve
   range (it framed the solver's contour arch in the pair's register, Stop 4) and the per-unit
   octave-nearest seat (selects the same octave, Stop 3). The bass keeps its anchor and figure-target
   frame; its span stays short of Bach's 20-36 st (measured 14 st, 9 pitches on the third), stated.
 - body_cycles 8 -> default 4 on third_above/third_accompanied/contrary/contrary_accompanied: 8-bar
   bodies, 10-bar pieces -- the corpus length of a short single-key canon. The 16-bar bodies existed
   only for the journey's phases.
 - The bare 2-voice genres leave the audition set (R-5's special case; they keep composing).

GATE: 358 targeted tests pass (canon_*, harmony_infer, gesture_*, episode_solver, weave_line_sounding,
seam_pivot); lawcheck --new-only clean on the edited modules; M008 clean; validate.py OK (349
findings). Confirming compose, all seven genres at C/1000, 8-bar bodies: 0 errors, 5-6 s each.
Harness, the four audition genres: every strict voice holds a minim (longest IOI 1/2), rest share
0.03-0.095 (band 0.04-0.20), staggered attacks 0.52-0.62 (was 0.30-0.52; band 0.75-0.79),
repeated-figure coverage 0.000, pcs per beat 3.1-3.45 (band 3.0-4.5). Renders for the ear:
d:\downloads\serenda\canon_breathing\landing\ (.mid + .human.mid + .note, four genres).

FINDINGS: #0349 implemented (Resolution: the subject axis landed; the journey axis closed by ruling);
#0354 implemented (the session's Resolution). cleanup.py archived both plus the closed queue.
Open, filed by the sessions: #0353 (NCT bands measured with the replaced reader), #0355 (inverted
image seated against a line it never sounds), #0356 (declared canon crossing reported as unplanned).

DOCS: canon_engine.md 11.11 (the ruling), canon_breathing_solution.md STATUS + "Scope ruling",
canon_breathing_specs.md S3.3 marked dropped, canon_engine_specs.md 14 + STATUS, brief STATUS,
presets/genres comments, constants_canon body_cycles comment, src/canon/_readme.md.
Also committed: five stray activity-log entries that had sat untracked in the main checkout.
