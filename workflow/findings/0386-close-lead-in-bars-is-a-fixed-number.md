---
id: 386
slug: close-lead-in-bars-is-a-fixed-number
severity: low
disposition: open
scope: close.close_length
rules: [D018]
blocked_by: []
---

## Problem

`CLOSE_LEAD_IN_BARS = 3` (`src/common/constants_planner_axes.py`) is a musical decision, how many
bars the final cadence's approach takes, and it comes from a fixed number. D018 itself names it as
known debt, as do the D018 DEBT row of `planner_authority_specs.md` §16.2 and item 26 of its §17.

Where it is read:

- `src/close/close_length.py:20-26`: `ClosePlan` asserts `lead_in_bars == CLOSE_LEAD_IN_BARS`;
- `src/close/close_length.py:60`: the length draw stamps it;
- `src/planner/register_events.py:83`: the A6 dominant-prep gather window;
- `src/planner/register_frame_draw.py:72`: `GatherSpec.bars_from_end`.

The specs give a design range of 2-3 bars and a measured band of "2-4 bars from the close".
`planner_authority_specs.md:1534` records that 3 was chosen partly so the §5.2 template invariant
holds at `close.bars = 1`.

## What a fix needs

- A corpus draw of the lead-in length per piece. The band is measured; its per-movement spread is not.
- `ClosePlan.lead_in_bars` carries the drawn value instead of asserting a constant, and every reader
  (the close engine, the register gather) takes the plan's value.
- The §5.2 invariant at `close.bars = 1` becomes a feasibility bound on the draw, not the reason for
  the number.

`CONTINUO_SHARE`, D018's other named debt, is not part of this finding. It was retired on 2026-09-15
with the rhythm plan it served, which the operator refused (`planner_authority_rejected.md` §9).

## Repro

```
git grep -n "CLOSE_LEAD_IN_BARS" -- src
```

## Update 2026-09-15 — #0346 leaves `ClosePlan` undrawn

#0346 (route b) moved both plan-time draws of `ClosePlan` — `--bars` in the driver and the mined length
route in `formal_planner` — onto the final cadence's own span, and retired `ClosePlan.span_bars`. The fix
sketch above never read `span_bars`, so it stands, but one premise moved: **no production code constructs
a `ClosePlan` any more.** `plan_close_length` is called only by `tests/close_engine_test.py`,
`FormalPlan.close_plan` is always None, and the two live readers of the lead-in
(`register_events.py`, `register_frame_draw.py`) read the `CLOSE_LEAD_IN_BARS` constant directly, never
`ClosePlan.lead_in_bars`. "Every reader takes the plan's value" therefore needs a plan-time draw site
that has to be created, not an existing one re-pointed. The line citations under *Where it is read*
predate the retirement; cite by symbol (`ClosePlan.__post_init__`, `plan_close_length`).

## Update 2026-09-16 — the body's dominant preparation doubles Bach's own (#0394)

Chaz, on #0394's checkpoint for invention C/1000: the close "prepares the dominant again". This is at the plan
level:
- `harmonic_planner_dominant` stamps V/V then V on the two body bars before every retrieved final
  (`unified_close.md` §3.3, S4.5);
- BWV 990's retrieved window opens on its own V/V (F#3).

The body's preparation and Bach's are therefore laid end to end. Whatever draws the lead-in has to know what the
retrieved window already prepares, so the approach is not stated twice. #0394 did not change this.

## Why its own session

It sits inside the close that every genre appends (the unified close), so a draw moves the final bars
of every piece. It needs its own mine, prediction and ear check. The survey close-out that surfaced it
only filed it.
