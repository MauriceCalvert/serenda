## 2026-08-24 (21:01) — Gait opening plants the root -- finding 0315 opening scope landed

Family A of the /goal "drive all errors to 0" sweep (dances + rondo).

FIX: the gait bass now plants the ROOT at the piece's FIRST sonority (finding 0315's
stated remaining scope). `_gait_bass_pos` gains a `require_root` flag; `_lay_bass_bar`
sets it when `bar_start == 0 and j == 0` (absolute onset 0, first strong beat) -- the
one vertical where the span-open seam-imperfect force does NOT apply, because that force
is a dodge against a parallel into a PRECEDING cadence stamp and the piece opening has
none. There it plants the root instead of an imperfect inversion.

ROOT CAUSE: the opening downbeat was forced imperfect (third/sixth below the melody) to
keep span seams parallel-clean. At the true opening there is no preceding material, so the
guard was pure harm -- it forbade the rooted tonic the structural-arrival rule
(check_rooted_arrivals) requires. With the melody opening on the root, a rooted bass is an
octave (perfect) -- exactly what the guard rejects -- so it fell to the third.

CONFIRMED (bar-1 unrooted_arrival cleared; exactly one note changes at the opening,
nothing downstream): minuet(53) 3->2 (bar-1 bass A3->F3), hornpipe(52) 3->2,
sarabande(55) 4->3, bourree(50) 3->2. No follow-on faults.

TESTS: 3 new in gait_test (positive require_root; a must-reject raise; an end-to-end
rooted-opening). 30 passed / 2 xfailed. The two minuet whole-piece xfails stay red on the
bar-16 residual, re-pointed to finding 0310.

REATTRIBUTION: finding 0315 conflated two root causes. The bar-16 "V arrival" is NOT the
gait -- bars 15-16 are a driver-rendered cadence STAMP whose template resolves V->I a
half-bar before the grid's planned V slot = finding 0310. The interior ii chord_not_stated
is the two-voice chord-statement gap (#0314 family, root-essential after the 2026-08-24
checker relaxation).

REMAINING (separate root causes, untouched here): B) bar-16 final V (0310; every dance +
rondo), C) interior ii root not stated (sarabande b25, bourree b14), D) violin_rondo
physical_leap (b8/b11).

PRE-EXISTING, unrelated: tests/periodic_test.py::check_periodic_performs_once_no_reprises
fails on baseline (KeyError 'figuration'/'variation'; MODELS has neither -- stale after a
model rename). Not touched.
