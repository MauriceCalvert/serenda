---
id: 0288
slug: close-length-cdf-has-a-lone-outlier-tail-at-15-bars
severity: medium
disposition: wontfix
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

## It ALREADY breaks composes — measured 2026-08-07, and this is no longer hypothetical

`tests/figuration_test.py` carries **4 failures at HEAD**, all the same message:

```
prelude: a drawn total of 12 bars less the close's 5 leaves a body of 7,
below MIN_BODY_BARS (8)
```

The mined prelude CDF starts at **10 bars**, with 2.4% of its mass at or below 13. Close length is drawn
**independently of piece length** — that independence is the measured fact this design rests on
(rho = -0.044) — so nothing stops a 5-bar close being drawn for a 12-bar piece. The body goes
negative-ish, the assert fires, and **those seeds cannot compose at all.**

So the tail is not only a 19-bar-append problem at the top. **The same independence breaks the
bottom**, and it breaks it today, not at some future audition. Candidate 4 below — bounding the close
against the body — stops looking like a proportional reserve in disguise and starts looking like a
**feasibility bound**, which D018 explicitly exempts. That is the reading to test first.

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

## RULED 2026-08-07 — bound the close against the body, as a FEASIBILITY bound

Operator ruling. Candidate 4 below, and the reasoning that makes it legal is the one the live
failures exposed: **a bound that prevents an infeasible body is a feasibility bound, which D018
explicitly exempts, not a musical proportion.** It was previously refused as a proportional reserve
in disguise; the 4 red tests changed that reading, because the independence now breaks composes at
both ends rather than merely risking an odd one.

**It must be written as a feasibility bound and not as a proportion**, or it becomes exactly the
thing §5.3's independence finding refuses:

* the bound's only job is to keep `body >= MIN_BODY_BARS`; it may not scale the close to the piece;
* it fires on the FEW seeds that would otherwise fail, and is inert on the rest — so the drawn close
  length is unchanged for the overwhelming majority and the measured distribution is preserved;
* it is recorded in `planner_authority_specs.md` §16.2 as a bound, not as a musical constant, and is
  therefore lawful under D018's first exemption.

The top end falls out of the same rule: a 19-bar close on a 29-bar body is not infeasible, so a pure
feasibility bound does **not** fix it. Whether the 15-bar tail should also be capped is left open
below and is an ear question, not a correctness one.

## Resolution shape — the candidates as filed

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

**`wontfix`, operator 2026-08-07.** Not refuted — declined. The 2026-08-07 ruling above (candidate
4, the feasibility bound) is superseded by it and was never built.

The reason is direction, not merit: the close engine is step 3 of a build order the VM ruling of the
same day retires. Bounding a close draw inside `src/planner/genre_length.py` is work in an engine
the project is migrating off, and the operator declined to spend it there.

**What this leaves behind, deliberately and on the record.** The four failures in
`tests/figuration_test.py` measured above are REAL, they are at HEAD, and I re-confirmed them on
2026-08-07 before any of this session's work began:

```
4 failed, 27 passed
prelude: a drawn total of 12 bars less the close's 5 leaves a body of 7, below MIN_BODY_BARS (8)
```

They are **not a regression** and a future session must not read them as one. They are the drawn
prelude CDF (which starts at 10 bars) meeting a close length drawn independently of it (rho = −0.044),
on the ~2.4% of seeds where the arithmetic cannot leave a legal body.

Per the 2026-08-03 triage ruling those four reds are a bug in the work at hand, not a finding: they
go on the session outstanding list and are drained there. Closing this finding does **not** close
them, and re-filing them as a new finding would be the laundering that ruling forbids.
