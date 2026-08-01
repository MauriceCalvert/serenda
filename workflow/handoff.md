# Handoff -- 2026-08-01 findings drain

Read this, then `todo.cmd`. Every ruling below is also written into the finding it governs, so
the queue is self-describing; this file exists so a fresh session knows where it stands in one
read.

## What happened

The ready queue went **20 -> 8**. Thirteen findings closed and integrated: #0233, #0237, #0238,
#0239, #0240, #0242, #0243, #0245, #0247, #0199, #0201, #0204, #0236.

The **canonical corpus was rebuilt** with the count-in fix (#0242), the stated-ordinal selection
rule (#0239) and the register report (#0243). `certify: GREEN`. It is live at
`corpus/canonical.db`; the previous build is kept as `corpus/canonical_pre0242.db` and can be
renamed back. **Delete that file once you are satisfied.**

Four changes that MOVE NOTES were landed unauditioned, on the operator's standing authorisation.
Each is one revert away:

* the **device-schedule grammars** regenerated from `canonical.db` (#0204) -- modulation
  survives at 34%, and the pathological `bars` tail is gone;
* the **speller** no longer permits a false relation inside one line (#0245);
* `literal_repeat` reports as a **warning** over the repertoire (#0236);
* the **spun seat** reads the shared per-bar register target (#0229's A007 fork).

## Three things were built and then REFUSED on measurement

Recorded so they are not re-attempted:

1. **#0236's relaxation** (report a loop only where another voice loops too). Clears every
   real-Bach flag and takes all four generated reject fixtures to ZERO warnings. Five
   structural discriminators are now measured and dead -- see the finding.
2. **#0244's planning floor** (`planning_low()` in `_fig_seat_window`). Lifts the seat to 59
   against a target of 52 and spawns an unprepared dissonance on the first run.
3. **#0165 as "just a renderer branch"**. `_bar_figure_notes` role-indexes exactly three tones,
   so a scale needs its own bar builder.

## The eight that remain, and the rulings that unblock them

| # | ruling |
|---|---|
| **0229 + 0244** | Build the **span-centred target**: the target names where the cell's SPAN sits, root seated ~half the reach above it. Not the raised-constant version, not the planning floor (measured, refused). |
| **0246, 0165, 0123, 0134** | **GREENLIT to build.** Audition AFTER landing, not before. 0134 starts with the 2-voice RE-SCOPE, not the 4-voice spec. |
| **0248** | Regenerate to **scratch**, A/B the openings, then commit. Needs a canonical-schema reader in `build_samples.py` first. |
| **0207** | Phase 2 drives **register + density only**. Measure back with `scorer.tension_measure`; do not let step 4 read the plan. |

## Two corrections from that session, so they are not inherited

* The generated reject fixtures for #0236 ARE in the tree, at
  `tests/fixtures/repetition/reject/`. An earlier note in that finding said otherwise.
* `lawcheck_run.py` lints only the paths given as ARGUMENTS. Running it bare reports nothing and
  proves nothing -- that is how `check_l025` sat written-but-unwired. It is wired now, with a
  roster guard (`check_every_per_file_checker_is_wired`) that makes the same omission fail.

## Where the work is

Worktree `serenda-wt/drain-findings` on branch `s/drain-findings`, clean. `master` and `maurice`
are level with it. Prune the worktree when you no longer want it.
