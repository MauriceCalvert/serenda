---
id: 385
slug: prelude-length-window-is-provisional
severity: low
disposition: superseded
scope: planner.journey_planner
rules: [D018]
blocked_by: []
---

## Problem

The prelude's harmonic journey takes its length budget from an authored window, not the corpus.
`src/planner/journey_planner.py:30-33` sets `_TOTAL_BARS_MIN = 16` and `_TOTAL_BARS_MAX = 32`, and
marks both PROVISIONAL (T3): "replace with a mined prelude-length distribution -- the mine has size
stats but not a per-piece bar-count population yet (S6)". The module docstring says the same at
`:16-17`.

The journey does not set the piece's length either (`:8-10`). The spine rescales the journey's phase
boundaries onto `piece_total_bars`, which is decided elsewhere. `harmonic_journey_spine.md:3-9`
records two parts as not landed:

- S4 wiring item 3, where the journey's phase spans set `total_bars`;
- the device-tiling / phase alignment named at the end of §4.

A length taken from a fixed uniform window is a musical decision from fixed numbers (D018).

## Order

1. **The S6 mine.** Build a per-movement bar-count population for the prelude slice. Read
   `data/mined` first and the corpus DB only as fallback.
2. **S4 wiring item 3.** The journey draws its length from that population, and the draw sets
   `total_bars`.
3. **The device-tiling / phase alignment** waits for item 3: it cannot align to a length the
   journey does not own.

## Repro

```
git grep -n "_TOTAL_BARS_M" -- src/planner/journey_planner.py
```

## Why its own session

It is a corpus mine followed by a planner wiring change that moves every prelude's length. It needs
its own prediction, a distribution test (D018's falsifiable half) and an ear check. The survey
close-out that surfaced it only filed it.

## Resolution 2026-09-21 - SUPERSEDED, the premise is refuted: it is not a length

Commit on `s/f0385-lengths`. No behaviour changed; the code was saying something false and now says
what was measured.

**The blocker recorded in the code is FALSE.** It read "the mine has size stats but not a per-piece
bar-count population yet (S6)". The `motion_preludes` slice (the `prelude` genre's own
`schedule_type`) resolves BY CATALOGUE against the rebuilt corpus to its 20 movements, and their bar
counts are `15 16 18 18 18 19 19 19 20 20 26 27 28 28 29 33 34 35 35 39` - median_low **20**, mean
**24.8**, p10 **18**, p90 **35**, with `MAX(tKeyArea.bar_hi)` and `MAX(vNoteStrict.bar)` agreeing on
**20 of 20**. (The staged `provenance.json` is from a 2026-08-03 generation, so its stored ids no
longer address the same music; the catalogue numbers do.) There is no spine to state: the commonest
count is 18 and 19 at 3/20 each, 21-25 bars is a hole at **0/20**, and the population is two
clusters, 15-20 (10/20) and 26-39 (10/20).

**And it does not matter, which is the finding's own premise refuted.** "A length taken from a fixed
uniform window is a musical decision from fixed numbers (D018)" - but the window is not a length.
`plan_journey` is called from INSIDE `device_schedule_spine.spine_phase_keys`, which already holds
`total_bars`: `schedule_key_journey` takes `body_bars` off the device walk and adds the appended
close, so the piece length exists before the journey does. Every phase start `b` is then mapped
`round((b - 1) * piece_total_bars / journey.total_bars) + 1`, so only the RATIOS survive and the
journey's total is the DENOMINATOR the mined station proportions are rounded to. Substituting Bach's
bar counts for 16-32 would change which bar a boundary rounds to and nothing else. That is D018's
fourth carve-out, a mechanism parameter, not a musical decision - and the D018 violation signature
(an axis identical at every seed) is absent either way, since the total is drawn per seed.

Order item 1 is therefore ANSWERED (the population is measured and recorded, with its negative
result, in `harmonic_journey_spine.md` S6.5). Order items 2 and 3 are not this finding's D018 debt
at all: they are S4 wiring item 3 and the device-tiling alignment, already carried as NOT LANDED in
`harmonic_journey_spine.md`'s own status line, and the journey's total only becomes a length when
item 3 is built. Re-filing them as a D018 debt would be re-framing a premise a measurement refuted.

Changed: `src/planner/journey_planner.py` (the false blocker struck, the measurement and the
denominator fact stated at `_TOTAL_BARS_MIN`, the T3 line and `_allocate_bars`'s docstring corrected
to say "budget" rather than "length"); `docs/Tier3_Design/harmonic_journey_spine.md` S6.5 (the
population and the negative result). Values and behaviour are unchanged, so there is nothing to
audition.
