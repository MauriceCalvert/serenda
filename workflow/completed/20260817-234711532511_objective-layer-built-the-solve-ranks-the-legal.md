## 2026-08-17 (23:47) — Objective layer built: the solve ranks the legal set, audition set refreshed

Follow-up to the failed head-first audition ("close to random notes and many walls of
repeated notes") -- operator directed: build the objective layer, learning from the old SG.

Root cause (doc S11.9): feasibility-only solves sample legal NOISE -- legality defines the
set, music is the DISTRIBUTION over it, and nothing shaped that distribution; the old SG
was listenable because every solve MAXIMISED an ear-tuned objective. The "walls" were the
old adjacent-repeat HARD ban (S1.1) having been dropped without a replacement preference.

Built (doc S11.10):
- counterpoint/objective_melodic.py -- STEP 40, LEAP 10, RUN continuity 40 (#0088),
  RE-ARTICULATION price 25 (the wall killer). Weights copied from the old SG scale.
- counterpoint/objective_duet.py -- CONTRARY 30, DOVETAIL 15 (operator 2026-07-20),
  SUSPENSION 40 (cs_weights.yaml). Strong-beat-dissonance price not carried (hard law here).
- counterpoint/objective.py -- add_objective; solve.solve_best = one maximised solve per
  pair (deterministic-time 2.0, incumbent on timeout), no-good cuts force distinct pairs.
  sample_pairs (audition-refuted) DELETED. fill_library + bridge fill via solve_best.
- Feasible set untouched: the whole S6 conformance suite passes verbatim.
- Fixed in flight: export_roundtrip's fill test at 25/mode ground for minutes under
  optimisation (measured; the hang bisected to it) -- budget dropped to 3/mode, its claim
  is stratification not depth. _BEST_SOLVE_DTIME 8.0 -> 2.0 (old CS-solve scale).

Confirming 1-bar sweep: 382 pairs, 266 invertible, 243 all-three, 29 stretto, 25 PRIZES,
~4.7 min/unit. Lines are now directed music: pinned head then scalar spins with turns,
contrary motion, dovetailing, zero re-articulation walls. 42 targeted tests green.
Audition set REPLACED in d:\downloads (3 ranked + 9 prizes, both modes). NOT committed --
awaiting operator audition + approval.
