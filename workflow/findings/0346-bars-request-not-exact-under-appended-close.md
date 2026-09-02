---
id: 346
slug: bars-request-not-exact-under-appended-close
severity: low
disposition: open
scope: driver
rules: [L017, L021]
blocked_by: []
---

## Problem

`--bars N` is specified as the PIECE TOTAL, "N bars end to end" (`planner_authority_specs.md`
S4.4). The driver narrows the request to the body's share by subtracting `ClosePlan.span_bars`
(`driver.compose`: `body_request = total_bars - close.span_bars`), the S5.3 close BUDGET
(lead-in 3 + departure 1..15 + resolution 1 = 5 or more bars). But the close the engine actually
appends is the final cadence's own span (`close_append.append_final_cadence`: a 2-bar retrieved
Bach final, or a 2/3-bar template close) -- the S5.4-S5.9 lead-in/departure engine that
`span_bars` budgets for was never built (`unified_close.md` Stages 1-3 built the appended Bach
final instead). So the piece comes out `N - close.span_bars + final.bars`, i.e. 3 to 16 bars
SHORT of N.

The same gap sits on the MINED length route (`genre_length.draw_debt_body_bars`): a mined PIECE
total has `close.span_bars` taken off it to make the body, and the appended close gives back only
`final.bars`, so a mined genre (the sinfonia, the sarabande) composes ~3 bars shorter than Bach's
distribution says.

Before Stage 3 (carve-out) the request was even further off (`N - close.span_bars`, the close
carved INSIDE that): Stage 3 moved it from 5-off to 3-off and made the arithmetic visible, it did
not introduce it.

## Repro

```
compose --genre prelude --home-key C --seed 1000 --bars 32 --no-pdf --out output\lab
```

`batch_summary.txt` reports 29 bars (body 27 + a 2-bar appended final), not 32.

## Coverage

`--bars` on any bar-planned genre (device_schedule honours the request exactly as a BODY request;
the imitative/periodic debt routes take it the same way); every mined-length genre.

## Impact

Low: auditions use the genres' own lengths, and the discrepancy is a constant per piece, not a
musical fault. But the spec's sentence "the piece comes out at exactly N" is false as built, and
`ClosePlan.span_bars` now budgets for music that does not exist.

## Fix sketch

Decide what `ClosePlan.span_bars` IS now. Either (a) the S5.4-S5.9 lead-in engine gets built and
the budget becomes real, or (b) the request is narrowed by the final's own span -- which is known
only after the final is drawn, so `--bars` would have to be honoured by drawing the final FIRST
(the periodic spine already does this) and the mined route would take `final.bars` off the mined
total instead of `span_bars`. (b) also retires `close.span_bars` as a length term and leaves it
only to the bar-context multipliers. Operator's call; both are ear-neutral for un-requested lengths.
