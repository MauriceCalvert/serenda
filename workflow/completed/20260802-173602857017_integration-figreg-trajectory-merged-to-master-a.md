## 2026-08-02 (17:36) — Integration: figreg-trajectory merged to master, and bach2v-modulation pruned

Two worktrees closed out.

PRUNED -- `s/bach2v-modulation` @58beda9a. Fully merged into master
(`merge-base --is-ancestor` confirmed before the branch delete), clean tree,
nothing unique. Worktree removed, `.venv` cleared first so the recursive
delete could not stall on a Windows lock on `python.exe`, branch `-D`'d,
admin record pruned. No husk left behind.

INTEGRATED -- `s/figreg-trajectory`. This one was NOT disposable: `git cherry`
found four patches with no equivalent in master. What landed:

  * the per-bar figure register trajectory (#0229) --
    `src/planner/figure_register_trajectory.py` plus 232 lines of tests,
    the L025 deletion of `_thread_bar_octave`, and `octave_seats`
  * `docs/Tier3_Design/harmonic_grammar_campaign.md` (343 lines): the
    refutation and rewrite of the old #0255 into the campaign proper
  * findings #0265 (root motion is the defect) and #0264 (the hands collide),
    plus updates to #0207, #0229, #0244, #0246

A THIRD id collision had to be resolved on the way in. This branch had already
renumbered twice (0251/0252 -> 0255/0256 -> 0263/0264) and master then landed
its OWN 0263 (the English Suites carry no metre). The arriving finding moved:
register-gap 0263 -> 0265, with the four live links repointed. Its companion
0264 did not collide and kept its id.

The campaign doc's "committed, deliberately NOT fast-forwarded" note was
withdrawn -- this integration makes it false. Its substance was that the
trajectory's behaviour is symptom-level; that survives as a re-measure
instruction rather than as a reason to hold the branch off the line. The
independently-good parts (an illegal function gone, a crash gone, one hard
error gone) do not depend on the trajectory behaviour and were being held
hostage by it.

Checks before the ff: validate.py 258 findings valid (also re-run by the
pre-commit hook); the branch's targeted tests
(figure_register_trajectory_test, lawcheck_l025_test,
spun_applied_dominant_test) 25 passed. The merge of master into the branch
carried two markdown files and no code, so the tested code was unchanged by it.

Note for whoever picks up the campaign: the memory index claimed the register
trajectory was MERGED. It was not -- it sat unintegrated on this branch until
now. It is true as of this entry.

`s/analysis-pipeline` is still in progress and was left alone.
