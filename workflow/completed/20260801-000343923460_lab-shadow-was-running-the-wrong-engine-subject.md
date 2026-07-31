## 2026-08-01 (00:03) — Lab shadow was running the wrong engine; subject_runner and subject_stats revived

#0212 and #0174 closed; #0216 amended with a live defect it had inverted.

#0212: subject_runner's two dead imports repointed to theory.harmony / theory.metre. All
four blocking violations cleared in the same commit (the hook lints the whole staged file).
The L001 removal KEPT its behaviour instead of dropping it: the handler existed only
because the workers==1 shortcut ran the task inline, and through the pool
Future.exception() RETURNS the worker's exception as a value, so the boundary captures it
with no handler. main() now has one path instead of two.
Two corrections: the finding's 'add tools/lab to the test driver' remedy was ALREADY done,
and its five-untouchable-files table has decayed (run_mini.py is gone, publisher_test is
clean, and check_no_print now exempts tools/ wholesale).

#0174: rather than delete three dangling lines, removed the duplication that produced
them. subject_stats carried its OWN copies of the scorer weight tables, drifted twice:
stretto_viability (deleted by #0171) and harmonic_clarity, a component NO SubjectScore
field ever had -- silently aliased to tonal_answer_compat. Component order is now data at
its source; score() builds by name with a length assert. The CLI runs again. Its stated
blocker was stale: none of the ~30 prints fire any more and only one try remained, dead.

#0216: the finding says eight scripts CARRY a dead bootstrap. It misses that the same
refactor DELETED one that was load-bearing. shadow_runner.py lost its sys.path insert to
8de42a03 -- but lab_core runs it BY PATH with cwd at the shadow root, so sys.path[0] is the
shadow's tools/lab, cwd is not on the path at all, and the install resolves driver to the
REAL checkout. Demonstrated with a synthetic shadow. Every loader then derives its data
path from that file, so the shadow's PATCHED data/ -- the entire point of the lab -- is
never read: the lab composes the same piece whatever the knobs say, silently.
Restored, with the engine path now logged per run, and a 3-check test whose reject fixture
is the absence. The rule should read 'no bootstrap that re-adds THIS checkout's src', not
'no bootstrap in tools/'; the two shadow entry points are the sanctioned exception.
