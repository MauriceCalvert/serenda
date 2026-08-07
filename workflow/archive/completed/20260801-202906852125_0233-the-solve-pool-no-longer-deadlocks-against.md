## 2026-08-01 (20:29) — 0233 -- the solve pool no longer deadlocks against itself, and the rebuild gate is green

The finding's own first instruction was "reproduce it". Done: a check that
fills the pool and has every worker call solve_batch again HANGS against the
un-fixed code and fails on its 20-second ceiling, and passes in under a second
with the fix. Verified by reverting the guard, running, restoring. The whole
battery runs on a daemon thread under a wall-clock ceiling, because a deadlock
test that hangs the suite is worse than no test.

Fixed at the pool, not the call sites: a nested solve_batch solves INLINE. That
costs nothing -- the function is already documented as byte-identical to the
serial loop -- and it removes the deadlock by construction instead of by keeping
the two searches apart, which was a docstring claim nothing enforced.
SOLVE_WORKERS is now read when the pool is BUILT, so compose_run's write is
finally visible in its own process.

Not claimed: that this was THE cause of the observed 65-75-thread hang. The
mechanism is real, reachable and produces that signature; the composes that hung
were not captured.

Also this session, from the same gate: the canonical rebuild with the #0242
count-in fix, the #0239 stated-ordinal rule and the #0243 register report. 762
origin violations went to 1, and that survivor was MY checker, not the loader --
BWV 995's Gavotte II changes metre at the very bar line its origin lands on, so
measuring the bar in the movement's starting metre (3/8) called 0.94 of a 4/4 bar
2.5 bars. The rule now measures in the metre in force AT the origin, which is the
error class 0204 already warned about.

Outcomes on the rebuild, all three predicted before the run: BWV 855's fugue is
bars 1..42 again, matching the hand-measured oracle; BWV 775's two encodings
agree at last (both lead 0.000); and all ten fused prelude+fugue works now prefer
the prelude-only reading, 518-1207 notes instead of 1507-4381.

Two more red tests on master fell out of the gate, both the same stale-roster
drift: lab_manual_help_test hard-coded an affect list including `full` (whose
YAML @f97b8050 deleted) and a mislabel roster naming reject_crossed_minor_second
(which the knob diet hardened into a constant). The affect list is read from the
directory now; the mislabel roster asserts each id is still emitted, so the next
retirement fails loudly instead of guarding nothing.
