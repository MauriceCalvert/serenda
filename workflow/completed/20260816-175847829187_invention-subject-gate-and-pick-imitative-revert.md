## 2026-08-16 (17:58) — invention subject: gate-and-pick + imitative revert LANDED @ba246faf

Root of "invention subjects are boring/identical": the invention was on form:device_schedule,
whose within-bar spin (spin_bar_figure) collapsed its 2-4 bar SUBJECT into a 1-bar spun cell.
Reverted to form:imitative. Then the deeper root of the sameness: the head kopfmotiv selection
was ARGMAX over a deterministic score (+ a +0.5 gesture steer + best-per-rhythm), so one favourite
per brief. Replaced with GATE-and-PICK: dedupe admissible, rank by pair-viability, cap at
KOPFMOTIV_MIN_POOL, shuffle -- operator ruling "choose 20 selecting for feasible, then try" (blind
uniform-20 misses feasible heads for hard seeds; the full set is too slow). Retired the steers.
Added a head rhythm gate (long-note fraction <= 0.6, corpus p90 over tTheme). invention->stretto:
optional. Corpus-mined the running rhythm templates replacing the hand-authored ones (half hardcoded
a minim Bach never opens on) -- correct but currently INERT (head gestures win the selection).
Result: 4 seeds -> 4 distinct subjects, all compose (was 3 identical).

PROVEN and deferred: "every subject has a minim" is a COUNTERPOINT problem, not rhythm -- every route
to a minim-free running tail fails ~3/4 seeds because the CS solver needs held notes to counterpoint
a running subject in 2 voices. The fix is NOT reworking that solver but drawing the invention's
subject+CS from the DCP solver (serenda-wt/dcp-frame), which already generates hundreds of validated
triple-invertible strettable pairs -- its own integration work. Continuation gate-and-pick + the full
knob diet also deferred.

Gate: sg_gate_pick_test (anti-clustering + rhythm-gate falsifiers) + affected subject tests +
validate.py + lawcheck all clean. Spec: docs/Tier3_Design/subject_gate_and_pick.md.
