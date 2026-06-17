---
id: 33
slug: episode-planner-kopfmotiv-skeleton-unviable-for-gesture-pairs
severity: medium
scope: episode/episode_planner
rules: [D013]
disposition: implemented
blocked_by: []
---

# Some gesture-led pairs render at generate() but cannot be composed: episode_planner asserts "kopfmotiv skeleton must always be viable"

## Repro

On master (#0028 closed) AND on the #0032 branch — identical failure, so it
is NOT introduced by #0032:

```
# seed 44, Freude A, gesture triadic_ascending_3 (km 1,6,4)
python -c "import sys; sys.path.insert(0,'src'); import driver; from pathlib import Path; \
  driver.compose(brief_dict={'genre':'invention','affect':'Freude','seed':44}, output_dir=Path('output/_t'), trace=False)"
# generate() returns the gesture pair fine, then:
#   AssertionError: kopfmotiv skeleton must always be viable; check subject zones and CS
#   episode/episode_planner.py:390 extract_all_skeletons
```

For comparison, seeds 42 / 99 (also gesture-led) compose cleanly, and the
enumerated seeds 7 / 13 / 2026 compose. So the failure is specific to the
subject+CS of certain gesture heads.

## Cause (to confirm before fixing)

`episode_planner.extract_all_skeletons` (~line 390) requires a viable
"kopfmotiv" skeleton from the realised subject+CS pair and asserts it always
exists. A gesture head whose CS (now realised-clean and statement-walk-clean
under #0028/#0032) nonetheless yields no extractable kopfmotiv skeleton trips
the assert and aborts the whole compose.

This is the layer AFTER the subject-pair gate: #0028/#0032 guarantee the pair
is D013-clean in its statement alignment, but say nothing about whether the
episode planner can build a kopfmotiv skeleton from it. The two gates are
independent, so unlocking gesture pairs (the #0028 goal) surfaced this
episode-side fragility. It is a real blocker on actually HEARING the curated
gestures: master "closed" #0028 at the generator, but a seed-44 gesture piece
still cannot be composed.

## What this finding asks

1. Diagnose why the seed-44 gesture pair yields no viable kopfmotiv skeleton —
   subject-zone boundaries, CS rhythm, or the skeleton-extraction criteria —
   and decide the owning layer.
2. Either make `extract_all_skeletons` robust (a principled fallback / a
   clear rejection that the generator can react to) instead of a hard assert
   that aborts compose, OR add an episode-viability gate to the subject-pair
   selection so generate() does not emit a pair the episode planner cannot
   use (analogous to the realised-pitch selection filter, #0032).
3. Re-verify: a gesture-led seed that renders must also COMPOSE end-to-end
   (seed 44 is the standing repro).

## Relationship to #0028 / #0032

[[0028-allowlisted-gestures-hit-d013-in-statement-walk]] and
[[0032-cs-realised-coupling-hard-veto-over-constrains]] unlock gesture pairs at
the generator (D013-clean CS). This is the NEXT obstacle they expose, one
layer down (episode planning), exactly as #0028 was the obstacle #0027's
admission exposed. Pre-existing on master; surfaced, not caused, by #0032.

## Resolution (2026-06-17)

Confirmed cause (seed 44): the kopfmotiv zone `[0, 1/2)` holds the 3-note
`triadic_ascending_3` head, but the chosen CS opens with a single 1/2 note
spanning the whole zone -> 1 CS note < 2 -> the kopfmotiv skeleton is unviable
while fortspinnung is viable (10 CS notes). `extract_all_skeletons` aborted the
whole compose on `assert "kopfmotiv" in skeletons`.

The invariant was wrong: episode planning needs SOME viable paired skeleton,
not the kopfmotiv one specifically. `_select_skeleton` already cycles over
`_SKELETON_CYCLE` and returns the first AVAILABLE source from `episode_index`,
so a missing kopfmotiv is already handled by the selection logic. Fixed at that
layer (NOT by constraining the CS solve to subdivide the kopfmotiv zone, which
would re-introduce the #0032 over-constraint trap):

- `episode_planner.extract_all_skeletons`: `assert skeletons` (>= 1 viable in
  any zone) instead of `assert "kopfmotiv" in skeletons`.
- `episode_planner._select_skeleton`: the unreachable final fallback returns
  any available skeleton instead of `skeletons["kopfmotiv"]` (which would
  KeyError if kopfmotiv is absent).

Byte-identical for every pair whose kopfmotiv zone IS viable (the assert and
selection behave identically when kopfmotiv is present); only pairs that
previously CRASHED now compose, using the fortspinnung skeleton.

Verification: seed 44 now composes (36 bars, 277 notes, no parallel_perfect);
seeds 42/99/7/13/2026 unchanged. Full pytest 477 passed / 1 xfailed. New
falsifiable tests in `tests/episode_planner_form_test.py`:
`check_skeletons_tolerate_unviable_kopfmotiv` (unviable kopfmotiv + viable
fortspinnung -> no abort, selection still returns) and
`check_extract_skeletons_asserts_when_none_viable` (no viable zone -> still
asserts). Doc `docs/Tier4_Specs/subject_generator.md` unaffected; episode spec
note added.
