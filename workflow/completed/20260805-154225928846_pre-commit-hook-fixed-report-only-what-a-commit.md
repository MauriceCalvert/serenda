## 2026-08-05 (15:42) — Pre-commit hook fixed: report only what a commit INTRODUCES, not what its files already carried

The pre-commit hook's contract has always been *"pre-existing violations never block a
commit; any file you touch must comply"*, but it was implemented by filtering FILES --
taking "you staged it" to mean "you own its violations". That proxy is false twice, and
both showed up on 2026-08-05 within an hour of each other:

* **On a MERGE.** `git diff --cached` compares the index against the FIRST parent, so every
  file the other side changed reads as staged. Merging `master` into `s/a5stale` linted 27
  incoming files and blocked on two of master's own -- `device_schedule_model.py` (module
  82) and `figuration_spun_peer.py` (`_ranked_peer_positions` 32) -- neither touched by the
  branch. That merge went in with `--no-verify` on operator instruction.
* **On an ordinary commit into a file that already breaks a law.** A one-line docstring
  correction to `planner/harmonic_grammar.py` was blocked by its 102 statements, which the
  edit neither caused nor changed. The correction was reverted unapplied instead.

One bug: the FILE is the unit where the VIOLATION should be.

**The fix.** `lawcheck_run.py --new-only` lints the same paths at the commit's parents
(`HEAD`, plus `MERGE_HEAD` while merging) and subtracts, in a new `baseline.py`. A violation
is NEW when its count for an identity `(law, path, scope)` exceeds the baseline's -- you
added a second `try` -- or when its MAGNITUDE does: an over-cap module going 82 -> 83
statements is new; the same module going 82 -> 81 is not. That magnitude test is what makes
"don't make it worse" enforceable without blocking the commit that improves the file, which
a plain set-difference on the message would have done. Where two parents disagree the
baseline is the MAX over them -- a violation in EITHER parent is pre-existing, because the
merger authored neither.

`scope` and `magnitude` are new optional fields on `Violation`; only `check_m008` sets them,
and a checker that sets neither still diffs correctly by count. M006 goes through the same
subtraction rather than being exempted, so a merge carrying a pre-existing basename
collision is not blocked by it either.

WITHOUT the flag nothing is subtracted, so a direct run still answers "what does this file
break, in total" -- the question you ask when fixing a file rather than committing one.
That is why the flag is opt-in: the hook passes it, a person debugging does not.

**Confirmed against the three real blockers**, plain mode still reporting the truth:

    lawcheck_run.py            src/planner/harmonic_grammar.py   -> M008, 102 statements
    lawcheck_run.py --new-only src/planner/harmonic_grammar.py   -> clean
    lawcheck_run.py --new-only device_schedule_model.py peer.py  -> clean

Eleven falsifiable fixtures in `lawcheck_test.py`, including the ones that must REJECT: a
worsened module is still reported (82 -> 83), a second occurrence of a categorical law is
still reported, two oversized functions in one file stay distinct, and a brand-new file has
no baseline so everything in it is new. The falsifying partner of the first -- 82 -> 81 is
NOT reported -- is what pins identity to `(law, path, scope)` rather than to the message.
`MERGE_HEAD` detection is pinned by a fixture that leaves a real repo mid-conflict.

68 of 69 tests pass. The one failure is PRE-EXISTING and unrelated: M006 is red on master
because 27ee3a82 (2026-08-02) added `src/analysis/proof/roundtrip.py` and
`tools/analysis/roundtrip.py` in one commit. Recorded in `workflow/todo.md` with its repro,
not filed, and explicitly NOT hidden by this change -- that test calls `check_m006` over the
whole project directly rather than through the hook.

**Not fixed here, and stated rather than left to be discovered:** the hook lints the WORKING
TREE, not the index, so a staged fix left dirty in the working tree is judged on the wrong
bytes. That is a second contract and a separate change; it is recorded in `pre-commit.sample`
and the README.

**The installed hook is NOT updated by this commit.** `.git/hooks/pre-commit` is a local
install in the shared common git dir, so changing it would silently alter every live
worktree at once. Re-install after integrating:

    cp workflow/tools/lawcheck/pre-commit.sample .git/hooks/pre-commit
