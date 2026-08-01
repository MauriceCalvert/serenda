---
id: 0238
slug: piece-digest-test-is-red-again-on-master-after-the-0225-rebuild
severity: high
disposition: open
scope: tests/analysis/piece_digest_test.py
rules: [E003, E007]
blocked_by: []
---

# `piece_digest_test` is red again on `master`: 5 of 13 checks, after the #0225 rebuild

#0226 fixed this test after the previous rebuild and is marked `implemented`. The #0225
rebuild (`@c511392f`) has broken it again, in the same class: the test pins corpus facts that
a rebuild is free to move.

## Repro

From the MAIN checkout at `c511392f`, clean tree, no other changes:

```
.venv\Scripts\python.exe -m pytest tests/analysis/piece_digest_test.py -q
```

```
5 failed, 8 passed
  check_absent_movement_throws_rather_than_returning_nothing
  check_the_only_break_in_the_surface_is_the_encoding_artifact
  check_the_music_proper_is_perpetual_motion
  check_both_octave_passages_are_found
  check_recurrence_recovers_the_episode_reuse
```

The bar-keyed failures are off by exactly one:

```
tests/analysis/piece_digest_test.py:179
  assert (15, 35) in literal and (16, 36) in literal
  AssertionError: [(16, 36), (17, 37)]
```

That is the #0225 fix landing as designed -- the grid is now stamped from the notated origin
rather than the first note, so a movement opening on a rest or an upbeat numbers its bars one
higher -- meeting expectations written against the old anchor.

## Why this is not #0226 reopened

#0226 was one pinned movement id. This is broader: the bar EXPECTATIONS are stale as well as
the id, and they are stale for a reason that will recur at every rebuild. A fix that merely
re-reads today's numbers buys one build. The test should address movements by catalogue (as
`analysis.io.selection` insists for exactly this reason -- "movement ids do not survive a
rebuild (S13), so a descriptor pinning raw ids goes stale silently") and assert relative
structure rather than absolute bar numbers, or move to the hermetic in-memory fixture.

## Not caused by #0235

Verified: the same 5 fail on `master` with no working-tree changes. The ornament collapse
touches `corpus_check` and adds `canonical_stream`; `piece_digest` reads through
`reader.load_any` -> `canonical_reader.load_movement`, which the collapse does not modify.
