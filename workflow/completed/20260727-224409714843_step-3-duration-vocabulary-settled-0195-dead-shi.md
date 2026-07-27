## 2026-07-27 (22:44) — Step 3 duration vocabulary settled (#0195) + dead shim removed (#0196)

Requantisation spec Step 3 (#0195) and #0196. No commit yet -- awaiting operator approval.

## #0196 -- dead gestures->src shim removed

Deleted `gestures/source/utility/inferkeysignature.py`, the two-line re-export of
`common.keysignature` that no gestures invocation could import. Re-confirmed the caller set
was unchanged before deleting: zero. Corrected `gestures/gesture_design.md:86`, which still
called `InferKeySignature` "(vendored)". The `gestures -> src` edge is now empty, which is the
point -- spec 5.1's boundary no longer has a live-looking precedent on the wrong side of it.

## #0195 -- the four disagreeing duration vocabularies

The analysis changed the shape of the question the spec posed. `VALID_DURATIONS_SORTED` was
never a legality vocabulary: its only consumer was `_nearest_valid_duration`, the snap used by
`augment`/`diminish`, and the name appeared nowhere else in the tree. Of the four disputed
values, three were already unreachable -- `1/32` needs a 1/16 input that `can_diminish` refused,
and `3/4`/`1/1` come only from `augment_cell`, which has no production caller. The whole live
disagreement was `3/32`, from halving a dotted quaver, and that path could not compose either:
`score_source._validate` rejects anything off the 1/16 grid, so it CRASHED rather than composing
an illegal 32nd.

So narrowing was not an ear question, and the operator ruled accordingly (option C): narrow the
planner to L006's set AND fix `can_diminish`, whose docstring claimed to test grid-membership of
the halved value but actually tested `d >= 1/8` -- necessary, not sufficient for dotted values.

Delivered: `src/common/constants_duration.py` owns `VALID_DURATIONS`; `theory.sg_constants_tables`
re-exports it so all sixteen existing import sites resolve unchanged; the snap is deleted in
favour of `can_augment`/`can_diminish` predicates plus asserts. `augment_cell` gained the
symmetric guard on the operator's call -- it would otherwise have silently clamped 3/8 and 1/2
both to 1/2 for whoever wires it up. `docs/Tier4_Specs/music_math.md` corrected: it listed a
ten-value set matching neither the code nor L006 and named a nonexistent
`andante/shared/constants.py`.

## Confirmed by measurement, not argument

The behavioural change is that a cell carrying a dotted quaver now takes the scheduler's
`restate` branch instead of `diminish` (`derivation_scheduler.py:218-222` already handled
`drive == False`, and its own comment reads "diminish when on-grid, else restate" -- the
stricter guard is what that comment always described).

The composed output has 15 dotted quavers in it, so the branch is live rather than hypothetical.
Baseline-vs-changed compose of `prelude Dm seed 1000` in ONE checkout (revert, compose, restore
-- never across checkouts): `.note`, `.trace` and `.mid` all BYTE-IDENTICAL. 35 bars, 437 notes,
0 errors both sides. Bob's ear gate is moot on byte-identical output; there is nothing to
audition.

## Found in passing

Filed **#0197**: M006 is violated on `master` -- `src/annotation/model.py` (2026-07-08) and
`src/grammar/figures/ritornello/model.py` (2026-07-22, arrived at `49c1b72`) share a basename and
NEITHER is grandfathered (the law exempts only names created on or before 2026-06-29).
`tests/sg_rhythm_enum_test.py::check_filenames_unique` is a standing red on master because of it.
`workflow/tools/lawcheck/check_m006.py` cannot catch it: the pre-commit hook passes only staged
files, so a commit touching one `model.py` never sees the other.

Also fixed two pre-existing L019 non-ASCII violations in `thematic_transform.py` (an accented
project name in two docstrings) -- present at master, in a file this work already edits, and they
would have failed lawcheck on the commit.

## Checks

`lawcheck_run.py` over the changed .py files: clean (note that invoking it with no arguments
lints an EMPTY path list and exits 0 -- that is not a pass). `validate.py`: 190 findings valid.
`cell_transforms_test.py` 14 passed, including three new reject fixtures and one acceptance
fixture (E007). Wider duration-touching selection: 94 passed, 1 failed -- the failure is #0197,
pre-existing and unrelated.

## Remaining

Step 5's vocabulary hoist is DONE (it was the same `thematic_transform.py:22` hoist as Step 3;
spec 8 names it as the single hoist and keeps all 72 module-policy sites local). Spec 8's
separate "real duplication worth fixing" list is policy-level, and Step 5 says vocabularies only
-- needs an operator call on whether it is in scope. Step 6 (full rebuild + certify, batching
#0194 and #0192, fixing 6.4's hardcoded `--run-date`) is untouched and needs approval plus a
decision on the build target.
