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

## Update 2026-09-05 — operator ruled (b); the analysis found what (b) has to break first

**Ruling (operator, 2026-09-05): take (b)** — retire `close.span_bars` as a length term, narrow the
request by the final's own span, drawing the final first.

Analysis before building found an obstacle the Fix sketch did not know about, plus a latent defect
that (b) turns out to be the cure for. Both are stated here because they change what (b) costs.

### The obstacle: the final's identity is CIRCULAR on body length

The final cannot simply be "drawn first", because **the drawn final depends on the body length it is
supposed to determine**:

```
cadence_planner.build_cadence_spec:  variant = cadence_rng.randint(0, _VARIANT_MAX)
cadence_planner.plan_cadences:       interiors are built FIRST, in bar order, then the final
```

`variant` comes off a single shared seeded stream, so the final's variant is a function of **how many
interior cadences were built before it**. That count depends on `body_bars` twice over — arrivals are
filtered by `resolution >= body_bars - 1`, and `apply_budget_demotion(total_bars=body_bars)` drops the
lowest-tension survivors against the budget. So `body_bars -> interior count -> stream position ->
final.bars`, and (b) needs `final.bars -> body_bars`. A driver-side pre-draw would consume the stream
at a different position and predict a DIFFERENT final from the one the planner then draws.

Everything else (b) needs is already available at the driver's narrowing point:
`brief.metre`, `brief.mode`, `brief.home_key`, `brief.seed`, `len(scoring.assignments)`, and
`running_subdivision` — which is pure brief arithmetic (`Fraction(1, brief.base_subdivision)` when
`rhythmic_archetype` is running or `continuous_flow`, `composition_model/base.py:205`). The variant is
the only circular term.

### The latent defect this exposes: `--bars` silently swaps the closing gesture

Because the final rides the interiors' stream position, **changing `--bars` changes which Bach final is
drawn** — `--bars 31` and `--bars 32` can close with different gestures, for no musical reason. The
same is true of any change that adds or drops one interior cadence. This is invisible today and is not
what a length request should do. It needs no separate finding: (b) is its cure.

### What (b) therefore requires

1. **The final draws its variant from its OWN seeded stream** (`random.Random(seed + <final salt>)`),
   independent of the interiors and of body length. This is the load-bearing change; it is also the
   defect fix above, and it makes the final's identity a property of the piece rather than of its
   length.
2. **A pure `final_span_bars(...)`** the driver calls to narrow the request, sharing the draw with
   `build_cadence_spec` so the two cannot diverge — retrieved path returns `retrieved.bars`, template
   path returns `load_cadence_template(draw.template).bars`. Neither needs the arc or `total_bars`
   (only `_octaves_for` does, and it is past the span decision).
3. `driver.compose`: `body_request = total_bars - final_span_bars(...)`, and
   `genre_length.draw_debt_body_bars`: `body = total - final_span_bars(...)`, both replacing
   `close.span_bars`.
4. `ClosePlan.span_bars` stops being a length term and is left to the bar-context multipliers.
5. E007 guard: a fixture asserting `final_span_bars(...) == plan_cadences(...)[-1].bars` across a
   matrix of (mode, metre, subdivision, seed), so the shared-draw contract is falsifiable.

**COST, and why it needs the ear before it is built:** step 1 changes the final's variant, so **every
piece's closing gesture changes once** — a strictly larger blast radius than #0352's (which kept the
same drawn final and only stopped re-striking held notes). It is a one-time, deliberate change, and it
buys both an exact `--bars` and a close that no longer depends on the piece's length. That trade is the
operator's, and it was not visible when (b) was chosen.

## Update 2026-09-15 — the bar-context multipliers are gone

The operator refused the rhythm plan and its planner-axis artefact (`planner_authority_rejected.md`
§9), and `close/close_context.py` and `planner/rhythm_plan_context.py` were deleted with them. Item 4
above kept `ClosePlan.span_bars` only for those multipliers, so once (b) lands the field has no
consumer at all: retire it outright rather than keeping it for them.
