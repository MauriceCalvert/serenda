---
id: 0288
slug: close-length-cdf-has-a-lone-outlier-tail-at-15-bars
severity: medium
disposition: open
scope: data/grammars/close_shape.yaml, tools/mine_close_shape.py, docs/Tier4_Specs/planner_authority_specs.md
rules: [D014, E007]
blocked_by: []
---

# The close-length CDF ends in a lone outlier, so the draw jumps from 6 bars to 15 and never between

The mined close-length distribution (#0283, 433 movements) ends:

```
[5, 0.9908]   [6, 0.9977]   [15, 1.0000]
```

**Bars 7 through 14 carry zero mass.** One movement in 433 has a 15-bar close, and because the CDF is
empirical, `inverse_cdf` maps every `u` in (0.9977, 1.0] onto 15 — so the draw returns **15 about
once in 430 pieces**, and never returns 7, 8, 9, 10, 11, 12, 13 or 14 at all.

Measured, not inferred: **3 of 1000 draws over seeds 1000..1999 returned 15.**

## Why it matters — the consequence is a 19-bar append

`ClosePlan.span_bars` is `CLOSE_LEAD_IN_BARS + bars + 1` = `3 + 15 + 1` = **19 bars**. Close length is
independent of total bars (ρ = −0.044, p = 0.365), which is a measured fact and the reason the design
refuses a proportional reserve — but it also means **nothing stops a 19-bar close landing on a short
body**. A `prelude` at seed 1000 composes 29 bars; a 19-bar append makes a 48-bar piece that is 40%
close.

This is faithful to the corpus and may still be musically absurd. Those are not in conflict: the
corpus's own 15-bar close presumably sat on a long movement, and drawing length independently is what
allows it to land on a short one.

## Where the strangeness actually is

Not in the maximum. **In the hole beneath it.** A distribution that can produce 6 or 15 but nothing
between is not a plausible model of anything; it is an artefact of estimating a tail from one
observation. The old 22-bar ceiling was almost certainly the same shape, which is why nobody noticed:
the ceiling was believed to be a dormant guard, and the spec said so in as many words until it was
measured.

## Repro

```
python -c "import sys; sys.path.insert(0,'src'); \
from close.close_shape import load_close_shape; print(load_close_shape().length_cdf[-3:])"
```

Then draw over seeds 1000..1999 through `plan_close_length` and count the 15s.

## Resolution shape — a ruling, not a fix

Four candidates, and the choice is a review-gate (E007), not a computation:

1. **Accept.** It is the corpus. One piece in 430 gets a very long close; the ear-gate at audition
   decides whether that is a feature.
2. **Truncate the tail at the last dense value** (`CLOSE_LENGTH_MAX = 6`), treating the 15 as an
   outlier outside the modelled range. Discards a real observation.
3. **Redistribute the outlier's mass across the empty span 7..15**, so the tail decays instead of
   teleporting. Invents structure the corpus does not attest — probably the worst option, and named
   here so it is not proposed later as the obvious compromise.
4. **Bound the close against the body it is appended to.** Tempting and dangerous: any such bound is a
   proportional reserve by another name, which §5.3's independence finding exists to refuse. If it is
   taken, it must be justified as a *renderability* constraint, never as a musical proportion.

**Do not resolve this by re-mining until the population changes.** The tail is what the corpus says;
the question is what the engine should do with it.

## Related

- **#0283** — the mine and the authored criterion that produced this CDF.
- §5.9's append is where a 19-bar close is first audible, so this should be decided before that
  audition rather than discovered in it.

## Resolution

<!-- Fill on completion: which of the four, and the ear evidence if any. -->
