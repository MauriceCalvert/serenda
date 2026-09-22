## 2026-09-21 (22:48) — Salvaged 27 files of orphaned work, landed four findings' worth

The follow-on drain session's first pass. Its subject was not a finding: 27 files of
measured, built work existed ONLY on disk, in two worktrees 0 commits ahead of master,
unreachable from any ref or reflog. They are now in git.

## Salvage

`s/f0435-seam` (12 files) committed at `f4ae9241`; `s/f0491-repeat` (15 files) was
committed concurrently by the previous session at `9ac6f45f` while this one was staging
it -- a visible race on the same worktree, resolved without a clobber.

## Landed

- **#0439 CLOSED** `implemented`. Its three classes ended as three different things: the
  hole fixed in code earlier, the pivot clash REFUTED by the corpus (our pivot half-bars
  sound 13/66 = 0.20 of their notes outside their own slot against Bach's 472/736 = 0.64,
  so the share rule that would object rejects 53 of his 57 seam half-bars), the register
  dip retired on two measurements.
- **#0404** measurement landed: the figure's skip-bounded notes are the defect and the
  added tone is NOT a seventh. The `src/realizer/spun_cell.py` change is provably
  DOCSTRING-ONLY -- ASTs compare equal after removing the module docstring -- correcting
  a docstring that had stated a rule the module stopped enforcing on 2026-07-13.
- **#0435** episode half landed and Bob-read. Stays OPEN on its residue.

## Bob on duetto G/1005: REFUSE, and it is a fault-scoped PASS

He named the inert exposition -- *"bars 1-16 have no harmonic event of any kind... so a
third of the piece circles instead of moving"* -- which is the duetto's face of #0496 and
not this change's population. The episode seams the change directed are in his PRAISE
unprompted (16->17, 28->29, 36->37, 37->38 *"the best-built join in the file"*, 44->45->46).

Decisive: **every seam he calls lurching is byte-identical on master.** Bars 4, 7, 20, 23,
39, 40 all match note-for-note at `51af0433`; the only bars the change moves in the whole
piece are 5 and 21. Bar 23 is mechanically #0500 -- the attestation reports `bar 23
mirror_stretto follower v0 2/7 notes`.

## Carried, not filed -- the operator must approve a finding and he is asleep

**Bob names parallel octaves at bar 7 on a surface the checker calls 0 errors, and he is
right.** `piece_checker_parallels.is_parallel_perfect_pair` is D013, which fires only on
two CONSECUTIVE common-offset verticals and scopes the hidden-motion class out by name.
The lower voice's passing A3 at 6.125 puts a non-perfect vertical between the octaves at
6.0 and 6.25, so D013 cannot see the upper voice LEAP a third into an octave the lower
voice steps into, three beats running. A direct/hidden octave is judged by no rule in
`src/checker/`. Pre-existing; a new law is design work.

## Gate notes paid for here

The `pre-commit` hook invokes a BARE `python`, which on this machine is the system
interpreter, not the checkout's `.venv` -- the one place the project's own rule is broken.
It fails CLOSED, so it is not a false green, but it lints under the wrong interpreter and
works only because `lawcheck_run.py` and `validate.py` import nothing outside the stdlib.

Master moved twice mid-integration; each ff was re-gated after its rebase, since `git
rebase` runs no `pre-commit` and `git update-ref` runs no hook at all.
