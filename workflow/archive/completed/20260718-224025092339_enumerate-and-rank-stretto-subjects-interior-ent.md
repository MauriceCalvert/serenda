## 2026-07-18 (22:40) — Enumerate-and-rank stretto subjects + interior-entry seam reseat

BUILT (uncommitted on s/enumerate-rank, pending audition):

1. enumerate-and-rank subject selection (the task). subject_generator/
   generate_stretto_rank.py (full-subject stretto RICHNESS = andante 50/30/20
   blend over viable_stretto_offsets, serenda-native quality term; + the
   stretto-genre gate stretto in {required,expected}; + K=12 budget) and
   generate.py (_collect_passers / _run_attempts_ranked / _select_pair). A
   stretto genre now enumerates the first K statement-clean pairs and ships the
   RICHEST full-subject stretto instead of first-passing. fughetta_C_42 ships a
   subject that strettos TIGHT (delay 1/2, three entries) instead of not at all;
   deterministic (A005); non-stretto/optional genres byte-identical (ricercar
   is optional -> unchanged).

2. Way-of-working surprise: the strettoable subject realised at 3 errors, not 0
   (the brief's premise that #0169/#0170 made forced-stretto subjects clean did
   NOT hold -- #0169 is consort, #0170 a downbeat breath). Baseline first-passer
   = 0 errors; the strettoable subject = 3 (2 entry-seam physical_leap + 1
   episode parallel). Stopped, diagnosed, operator authorised the entry-seam fix.

3. entry-seam reseat (operator-authorised): #0150's final-cadence seam reseat
   extended to INTERIOR development entries. Hoisted seam_octave_shift to
   planner/entry_planner_octaves.py (shared, whole-octave -> interval CLASSES
   preserved, no new parallels); imitative render_body reseats a breaching
   development entry toward its realised predecessor. Cleared BOTH physical_leap
   errors (3 -> 1). Cost: +1 voice_crossing WARNING (soprano below bass on this
   high subject).

REMAINING (operator ruling: stop surgery, file findings): fughetta_C_42 at 1
error -- the bar-24 episode-solver organum-fallback parallel_perfect (finding
0172, a deep episode-solver root) -- plus the reseat's crossing warning (finding
0173). NOT 0-error, NOT auditioned.

MERGED to master (b53ee82, ff): findings 0172/0173 + cleanup.py archive sweep
(60 log entries + 6 closed findings). maurice NOT ff'd (its tree is dirty: a
deleted design doc + untracked Brava/). Worktree kept (no prune).

Gate: 98 tests pass (generate_stretto_rank 13, sg_generate+stretto 60, realizer
regression 18, entry_seam_reseat 7); lawcheck clean.
