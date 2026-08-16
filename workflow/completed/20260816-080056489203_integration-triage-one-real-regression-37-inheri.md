## 2026-08-16 (08:00) — Integration triage: one real regression, 37 inherited, engine suite resurrected

Closing out `s/prelude-texture`. `git ff` had been aborted on a full-suite run of
46 failed / 3042 passed. Every one of the 46 is now accounted for.

**The engine suite has not run at all since a module split.** `tests/seam_pivot_test.py`
imported `_apply_seam_applied_dominant` from `planner.harmonic_planner_dominant`; the
function lives in `planner.harmonic_planner_seam`. A collection error ABORTS pytest, so
`3105 tests collected` was followed by `Interrupted` and zero engine tests executed.
Verified against master's own blob. One-line import fix; the file's 7 tests pass untouched.
Filed as #0309 (high, implemented) with the 37 red tests it had been hiding recorded as the
measure of the damage.

**`runtests.cmd` exits 0 on failure: REFUTED.** Tested the real script (collection error in
the engine root, other roots green) and a control replica isolating the `pause` /
`endlocal & set FAIL=1` mechanics, under `cmd /c ... < NUL` and both PowerShell invocations.
Every path returned 1 alongside `SUITE FAILURES`. No finding filed. The earlier reading was
of the script working correctly.

**The one genuine regression, root-caused.** `figuration_trading_test.py::
check_no_voice_crossing_in_any_trading_bar` asserted `up and dn` -- both voices sound -- on
EVERY figuration bar. Seed 3331 now walks onto a `D.solo` block at b24-26, and D.solo is by
definition "a single unaccompanied line (bass tacet)": `render_model_body` drops voice 1
across it. Both prelude schedules -- master's `preludes` and this branch's `motion_preludes`
-- have always carried D.solo in their transition tables, so the assertion was wrong from
the start and only ever passed because the walk had not landed on one. Bisecting the four
branch commits put the change at 9e77fe3f (the schedule swap), which REFUTES the standing
suspect, the `cell_kind` companion re-key at 11b62153.

The test now exempts exactly the plan's own `solo_bars`, and asserts the exemption -- a solo
bar MUST be bass-tacet and MUST still sound its upper line -- so a dropped voice cannot hide
behind it, plus a vacuity guard. Non-solo bars keep the original precondition unweakened.

**Triage of the remaining 42: all inherited.** Established, not assumed: full engine suite on
the branch and on a `git archive` of master (61b99647), same interpreter, PYTHONPATH-probed
import root. Branch 38 failed / base 37 failed; the set difference is exactly the one
regression above. Final gate on the fixed tree: 37 failed / 3058 passed, failure set
IDENTICAL to master's -- zero new failures, nothing masked.

No production code changed in this pass: two test files, one package readme, one finding.
