## 2026-07-20 (18:24) — DCP catalogue: OR criterion, CS rhythm-life, prizes, OOM fix

Second pass on the DCP subject-search tool + a core countersubject improvement,
all on s/dcp-search (post the 35379af first merge).

CS rhythm-life SCORING (core generator, all imitative genres, ear-approved by
the operator): root-caused the bland countersubject to a rhythm-blind
_solution_score (melodic variety + harsh + suspension only). New module
countersubject_rhythm_life (rhythm-variety weight == melodic; dovetail weight
15, highly rewarded per the operator) wired into _solution_score so a
rhythmically alive, interlocking CS beats a bland even-note stream at equal
pitch variety. An early-exit/cap/rhythm-sort experiment was tried and REVERTED
(byte-identical output -- the bottleneck is subject selection, which the
operator chose to leave to volume rather than change the generator).

DCP tool, OR criterion (operator ruling): a subject is kept if invertible at AT
LEAST ONE of the octave/tenth/twelfth; each is LABELLED with which (by interval
name 8/10/12, not diatonic steps). Ranked twelfth>tenth>breadth, then CS
rhythm-life, then stretto. Per-subject .stats.txt leads with the DCP verdict +
strettos + CS rhythm (subject_dcp_stats). The certifier realises the derivative
low + unbounded voice-ranges (verdict-neutral) to kill a 24k-line range-log
flood; the sweep also quiets the per-candidate pipeline loggers.

PRIZE carve-out: is_prize = all-three AND stretto; a dedicated `prizes:` manifest
section + prize_count, always rendered (prize_ stems) regardless of --n so the
rarest find is never buried.

MEMORY-OOM fix: a full --skeletons --workers 8 run OOM'd ~unit 33 (persistent
workers accumulate keep_all's heavy per-unit footprint across units) then a
BrokenProcessPool cascade lost half the sweep. Fixed with max_tasks_per_child=1
(fresh worker per unit; peak = workers x one-unit). Fault isolation had kept the
run alive (444 survivors + 100 demos saved).

Tool split into subject_dcp_pool (executor) + subject_dcp_run (orchestrator) for
M008. 38 tests pass (DCP + countersubject solver path), lawcheck clean.
