---
id: 0238
slug: piece-digest-test-is-red-again-on-master-after-the-0225-rebuild
severity: high
disposition: implemented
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

## Resolution

All 13 checks green. The fix is the one this finding names -- **assert relative structure,
not absolute bar numbers** -- and it was taken rather than the cheaper re-pin, because
re-reading today's numbers buys exactly one build and this file has now gone red at two
consecutive rebuilds for the same reason.

### The 4 bar-keyed failures were one fact, and that fact is #0242

Measured on the movement rather than inferred: BWV 855's fugue reports bars **2..43**, its
first onset at offset **0.75** -- one 3/4 bar in. The span is still the hand-measured 42 bars,
the doubling runs are still 19 and 38 bars into the music, and the episodes still recall each
other 20 bars apart. Only the ORIGIN moved. That leading empty bar is a MIDI count-in, which is
[#0242](0242-origin-tick-does-not-skip-a-midi-count-in-bar.md) -- so these four checks were not
reporting a digest defect at all; they were reporting a corpus one, in the least useful
possible form.

Every bar oracle is now stated as an offset from `_first_bar(rows)` -- the write-up's "score
bar 19" read as *the 19th bar of the movement*, which is what it always meant. The surface gap
follows the same rule: its absolute offset moved with the anchor, so what is asserted is that
the gap ENDS on the stranded onset, which is what makes it the encoding artifact rather than a
hole in the music.

**This is the falsifiable part.** Fixing #0242 will shift BWV 855's bars back to 1..42, and
this file must stay green without being touched. If it needs an edit, the assertions were
absolute again.

### The 5th failure was a different defect: a reject fixture pinned to the wrong guard

`check_absent_movement_throws_rather_than_returning_nothing` was matching `"no notes"`. #0225
moved the grid computation ahead of the note load, so movement `-1` now trips the missing-ppq
refusal first and never reaches the note guard. Both are loud, which is the whole contract; the
test was asserting WHICH loud refusal fires first -- a fact about call order. It matches on the
movement id now, so it stays a genuine reject (a reader returning an empty piece raises nothing
at all) without pinning an implementation detail.

### Falsification

Mutated all three relative assertions (doubling to the 18th bar, the literal recall to the 14th,
the span to 41) and confirmed each goes red, then reverted. The origin is read from the data, but
nothing else is: a structural move inside the movement still fails the check, which is what the
old absolute form was there to do and what the re-pin would have preserved only until the next
rebuild.
