## 2026-09-19 (23:16) — The imported 4-bar subject composes: the length draw is floored by the journey it must carry

## The defect

`tools/compose.py output/scarborough/scarborough4.yaml` refused: all 64 walks of the inventions
grammar rejected over a 21-bar development span. `_resolve_body_length` draws the body from a
mined per-genre CDF that knows neither the subject's length nor the key-arrival count, while
everything downstream scales with the subject -- the exposition costs `voice_count x entry_bars`,
every key area `entry_bars + MIN_EPISODE_BARS`. Invisible while every invention subject was 1-2
bars; fatal at 4.

## The fix, and the correction it needed first

`CompositionModel.minimum_body_bars` returns 0; `ImitativeModel` overrides it as
`minimum_total_bars(arrivals=..., **self.journey_bounds(brief=brief))` -- the arrival clamp in
`key_planner_arrival_jitter` solved for `total_bars`, taking the same dict by the same keywords so
the reservation and the floor cannot drift. `_resolve_body_length` floors the drawn body by it.

**That alone is a NO-OP for this repro, and the confirming run proved it**: the designed floor
came to 34 bars against a draw of 35, so nothing moved and the failure was byte-identical.
`journey_bounds` carried a second defect: `first_arrival_min_bar` was
`dev_start + MIN_EPISODE_BARS` while its own docstring said "the first arrival sits THAT FAR past
the exposition" -- that far being `min_area_bars`. `development_tiler` cuts the development at
its arrivals and every segment, the first included, must hold a statement and an episode, so the
old bound left a 2-bar first segment no block fits in. Corrected, the floor is 38 and it binds.

**The two authorities then agree exactly, which is the check that the number is derived and not
tuned**: at the floor the development span comes out at `min_area_bars * (arrivals + 1)` -- the
placer's own stated necessary bound, to the bar.

## What I got wrong, and what it taught

I predicted the corrected floor would STILL refuse, on the grounds that no segment of
`min_area_bars` can hold a ground block plus a panel and the walk always draws a panel. It
composed. `D.imitate` is GROUND-class, not a panel, and the conditioned draw found
`[D.trade, D.imitate]` on attempt 6 -- two ground blocks, no panel, exactly what four 6-bar
segments can hold. The surprise was a full stop and reading it out was the whole answer.

## Result

40 bars, 378 notes, **0 errors**, 15 warnings. Regression: invention seed 1000 BYTE-IDENTICAL to
its pre-change output; minuet, sarabande, hornpipe, sinfonia, duetto and the imported 1-bar
subject all compose 0-error and unchanged. 1029 targeted tests pass. `imitative.py` was 76
statements and the first draft pushed it to 86 -- over M008's cap, which `lawcheck` grandfathers
silently -- so the arithmetic moved to `key_planner_arrival_jitter`, beside the inequality it
inverts; 78 now.

## NOT fixed, and it needs his ear

The floor is TIGHT, and `max(drawn, floor)` PINS the body to it. The piece is four bars of
subject and two of episode, six times over, for forty bars, with no phrase of any other length
anywhere: the entry GRID fingerprints W1 deleted, rebuilt by arithmetic. Filed #0495 (filed as #0494; renumbered and RE-DIAGNOSED on the 2026-09-20 rebase) with the
candidate fixes (redraw from the distribution restricted to `[floor, inf)`; or reserve panel room
explicitly) and the ruling that picks between them -- whether a 4-bar subject SHOULD have sequence
panels between its statements at all.

The piece is also musically different from the one he approved (`output/audition/scarborough/`:
37 bars, tonic return at bar 30) -- now 40 bars with the return at 27. Not republished, not
auditioned.
