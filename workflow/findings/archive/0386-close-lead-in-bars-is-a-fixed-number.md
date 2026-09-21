---
id: 386
slug: close-lead-in-bars-is-a-fixed-number
severity: low
disposition: superseded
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

## Resolution 2026-09-21 - SUPERSEDED: 3 is a measured band's width, and there is no population to draw from

Commit on `s/f0385-lengths`. Two measurements, one of which kills the fix this finding specified.

**1. Where 3 comes from, and it is not authorship.** `planner_authority_measurements.md` S3, over
**239 two-actuator movements / 13,965 two-voice bars**, paired WITHIN movement: at **2-4 bars from
the close** the lower voice's busy rate runs x**0.76** (p=6e-06) and the upper x**1.06** (p=0.010);
at **5-8 bars** out the effect is non-significant in all three classes (0.96 / 1.01 / 1.14). The
band is three bars wide and its outer edge is measured. `CLOSE_LEAD_IN_BARS = 3` is that width.

**2. There is no per-movement spread to draw from, and S3 says so itself.** D018 requires a draw
*where the corpus gives a per-movement spread*. S3's own caveat: "these are multipliers pooled
across movements. How much the *multiplier itself* varies piece to piece is the same hierarchical
question one level down, and it is **unmeasured**." So "a corpus draw of the lead-in length per
piece" - this finding's first requirement - has nothing to draw from today.

**3. The harmonic quantity that DOES have a per-movement spread is a different quantity, and
drawing it would be wrong.** `tools/probe_close_lead_in.py` (built by a killed session, salvaged at
`a109e410`, run here against the rebuilt corpus) measures the at-home run immediately before the
close - the spec's own definition of the lead-in, "still harmonically at home":

```
strict-2-voice corpus: at-home bars immediately before the close (47 movements state no final cadence)
  departing    n   77  p10 0.0  median 1.0  p90 2.0  max   8   room for 3 bars in 7/77    room for 0 in 25
  never left   n  128  p10 0.0  median 1.0  p90 3.0  max   6   room for 3 bars in 16/128  room for 0 in 27
```

Median **1 bar**; a 3-bar at-home lead-in fits **23 of 205** movements. Read naively that refutes 3
- but the probe's own docstring names the trap, and it is the trap this finding walked into: the
lead-in is a TEXTURE band (S3 measures busy-voice rates, not harmony), and the at-home room is a
FEASIBILITY reading of the harmony it must sit in. Drawing the texture window from the harmonic
population would collapse a measured 3-bar effect to ~1 bar off a measurement of something else.
That is the negative result, and it is recorded at the constant's declaration so it is not redone.

**4. The finding's second and third requirements are unbuildable as written, and the reason is now
repaired.** Its own 2026-09-15 update recorded that no production code constructs a `ClosePlan`.
`ClosePlan.lead_in_bars` was a field that was ALWAYS `CLOSE_LEAD_IN_BARS`, asserted to equal it, and
read by nothing - production or test. It is removed. The constant now has exactly one live meaning,
the REGISTER GATHER window (`planner.register_events` A6, `planner.register_frame_draw`'s
`GatherSpec.bars_from_end`), which is the same three bars S3 measured. The `close_harmony` and
`formal_planner` readers its declaration claimed never existed; that comment was drift and is fixed.

**5. The dominant-preparation observation (the 2026-09-16 update) is unaffected and belongs to
#0394's scope.** Whether the body's V/V-then-V doubles the retrieved final's own preparation is a
harmonic-plan question in `harmonic_planner_dominant`, not a lead-in WIDTH question; nothing here
moves it either way.

Disposition `superseded`: the premise - "it must become a draw" - is refuted by measurement. Not
`implemented`, because 3 did not become a draw; not `wontfix`, because the debt is discharged rather
than declined.

Changed: `src/close/close_length.py` (`ClosePlan.lead_in_bars` and its assert removed);
`src/common/constants_planner_axes.py` (the drifted reader list corrected, the two measurements
stated at the declaration); `docs/Tier4_Specs/planner_authority_specs.md` S5.2/S5.3/S16.2/S17 item
26; `docs/Tier1_Normative/laws.md` D018's audit clause, whose list is now empty. `CLOSE_LEAD_IN_BARS`
keeps the value 3, so no composed note moves and there is nothing to audition.
