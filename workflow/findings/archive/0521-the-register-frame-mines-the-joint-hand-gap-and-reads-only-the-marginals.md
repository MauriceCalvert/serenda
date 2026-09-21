---
id: 521
slug: the-register-frame-mines-the-joint-hand-gap-and-reads-only-the-marginals
severity: high
disposition: wontfix
scope: planner.register_frame_draw / register_script_costs / register_script_solve (the DP places each voice from its own marginal), data/mined/<slice>/register_frame.yaml (`gap_q`, mined and read by nothing)
rules: [L003]
blocked_by: []
---

# The register frame mines Bach's inter-hand gap and then places each hand from its own marginal, so the one joint fact it measured is thrown away

## The measurement that found it

`data/mined/inventions/register_frame.yaml` carries, per movement, a **`gap_q`**: the per-bar
`(upper - lower)` p10/p50/p90 of Bach's two hands (`mine_register_m1.measure`). Over the fifteen
two-part inventions:

| | p10 | p50 | p90 | within-piece spread |
|---|---|---|---|---|
| **Bach, 15 inventions** | **10.8** | **18.0** | **25.1** | **13.9** |
| master `030412c5`, 12 composed inventions | 10.3 | 17.5 | 23.3 | 12.5 |
| the same, entries seated from the register plan (#0520, one rung) | 13.0 | 19.8 | 26.2 | 13.6 |
| the same, ladder | 13.4 | 21.0 | 29.3 | 15.1 |

Same basis both sides: bar -> MEAN midi per hand, close window and final cadence bar dropped,
exactly as Bach's own mine drops them (`tools/probe_hand_gap.py`, shipped with this finding).

**Master already reproduces Bach's whole distribution to within a semitone at every quantile, its
spread included.** And seating the entries from the register plan moves every quantile 2-3
semitones WIDER.

### Re-measured 2026-09-21 on branch `s/f0516-apex`, and the round number was too kind

Same sweep (C, G, Am, Dm x 1000-1002), n=11 -- `Am/1001` now refuses in the episode renderer
(a voice crossing at bar 12 beat 3, #0472's class, L030, pre-existing and nothing to do with the
register). Every median lands on the row above to 0.1, so n=11 and n=12 agree:

| | p10 | p50 | p90 | spread |
|---|---|---|---|---|
| Bach, 15 inventions | 10.8 | 18.0 | 25.1 | 13.9 |
| this branch (= master, docs-only), 11 inventions | 10.3 | 17.5 | 23.3 | 12.5 |
| **master's signed error** | **-0.5** | **-0.5** | **-1.8** | **-1.4** |
| #0520 one-rung's signed error | +2.2 | +1.8 | **+1.1** | **-0.3** |

**"Within a semitone at every quantile" is NOT what the numbers say, and the correction matters.**
Master is inside half a semitone at p10 and p50 and **1.8 semitones NARROW at p90** -- its top
quantile is the one place it misses. And on the two statistics master misses by most, **#0520's
plan-seated build is the CLOSER of the two**: p90 +1.1 against master's -1.8, within-piece spread
-0.3 against master's -1.4. Master wins on total absolute error (2.8 vs 5.1 semitones over the
three quantiles) and loses on the swing.

So the measurement does not say "master is right and the plan is wrong". It says the two are 1-2
semitones apart in opposite directions on a mined statistic neither of them was written to hit --
which is the shape of a question the ear answers, not the arithmetic. See § *What the operator
must decide*.

## The root

`gap_q` is loaded (`register_frame_load._MOVEMENT_KEYS` permits it) and **read by nothing**. The
frame keeps only the per-voice marginals -- `home`, `home_sd`, `apex`, `opening`, `gather` -- and
`register_script_costs` places each voice against its own `home_centre`, independently, with no
term relating the two.

**Two marginals cannot reproduce a joint distribution.** Bach's hands move together; two
independent per-voice placements on an octave lattice do not, and the error compounds because each
voice rounds to its own nearest rung and the two round the same way only by luck. The frame
measured the joint fact, recorded it in its own artefact, and the solver never asks for it.

That is why obeying the plan makes the spacing worse than ignoring it: the fault-ranked grid the
plan replaces lands on Bach's joint distribution by accident, and the plan's marginals do not.

## What this overturns

**#0466's premise.** It holds that the invention's hands "lurch" and that a register plan should
steady them. Bach's own gap swings about 14 semitones within a single invention (BWV 772: p10 8.2,
p90 22.1; BWV 776: 7.5 to 28.7), and master's swing is 12.5. *The gap is not supposed to be
steady, and ours is not less steady than his.* What Bob hears as a gulf is not a deviation in the
gap's distribution -- master matches Bach -- it is that our hands never CROSS and never share
compass (0 crossing bars in 37, 85% of verticals an octave or wider), which is a property of the
lines, not of the spacing. He said so himself, twice, unprompted: *"the two hands are being
written against a shared chord rather than against each other."*

**And #0520's ruling.** It asked which rung the pair should take. Neither: an octave lattice moves
the gap by 12 and the error being chased is 3. The near-rung build measured that directly -- it
cost a refused seed and still did not reach master's spacing.

## What the fix has to do

Target `gap_q`, which is a DISTRIBUTION, not a point: the gap should sit near 18, reach down to
about 11 and up to about 25, over the piece. A per-span node cost can only aim at a point, so this
is not a cost-term change -- it is the register EVENT chain, which is the one part of the design
built and never wired (`DPSpan.event_target` has no production caller at all). An event is what
says *where* the hands close and *where* they open, and `gap_q` is what says how far.

**Falsifiable half, and it already exists:** `tools/probe_hand_gap.py` against the slice's own
`gap_q`. A register plan that governs the entry seat must reproduce p10/p50/p90 to about a
semitone. Re-measured, that target is **already met at p10 and p50 by the thing the plan
replaces**, and missed by 1.8 at p90 -- where the plan-seated build is the closer of the two. So
the target exists and is falsifiable, but it does NOT rank the two candidates: see § *What the
operator must decide*.

## Repro

One output directory PER PIECE -- the probe globs `output/<prefix>_*` and reads one piece per
directory, and it takes a label as its second argument:

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --out output\f0521_C1000 --no-pdf --mechanical
(repeat over C, G, Am, Dm x seeds 1000-1002)
set PYTHONPATH=. && .venv\Scripts\python.exe tools\probe_hand_gap.py f0521 master
```

Compare against `data/mined/inventions/register_frame.yaml`'s `gap_q` rows (median the per-movement
p10/p50/p90, which is what the probe does on our side).

## Why its own session

It changes what the register authority is FOR on the imitative path: from placing two voices to
placing a relationship. That is the event chain, it moves notes in every imitative genre, and it
has a measurable target for the first time.

## What the operator must decide

**Nothing can start until this is answered, which is why this finding is `assignee: operator`.**

**The question: is a plan-governed entry seat still wanted on the imitative path?**

Why it is yours and not a session's. This finding's build item is the register EVENT chain
(`DPSpan.event_target`, wired to nothing today), and the whole case for it was that obeying the
register plan would fix the hands' spacing. The measurement removed that case:

1. Bob's founding sentence -- *"nothing keeps the gap between the hands steady"* -- asks for
   something **Bach does not do**. His gap swings ~14 semitones inside one invention.
2. The thing the plan would REPLACE (the fault-ranked grid) already lands on Bach's `gap_q`
   inside half a semitone at p10 and p50.
3. What is left is 1-2 semitones at p90 and on the within-piece swing, in **opposite directions**
   for the two candidates -- master too narrow, the plan-seated build too wide at the bottom and
   better at the top.

Building the event chain to close a 1-2 semitone gap on a mined statistic is exactly *"we're
chasing statistics, not nice music"*, and a corpus gap is a diagnostic, never the work item. A
session cannot rule itself out of that trap; only you can.

**What you would hear, if you want the ear rather than the ruling.** One invention, B alone, no
A/B: `invention C/1000` with its entries seated from the register plan (#0520's one-rung build
exists on `s/w5-entryseat` and is explicitly NOT to be merged as built). The question that answers
is the only one the numbers cannot: *does the register sound planned?* If it does not, the event
chain buys nothing, S4's plan-governed entry seat should be dropped on the imitative path, and
this finding closes `wontfix` -- the gap work is finished and W7's line work is where the gulf
actually lives.

**What is already done and needs nothing from you.** The measurement, the refutation of #0466's
premise and of #0520's ruling, the falsifiable target and its instrument
(`tools/probe_hand_gap.py`), and the doc drift: `register_script_solve`'s docstring,
`register_authority.md` §7 item 8 and `register_authority_specs.md` §4.4 all claimed that "the
steadiness the ear asks for comes from the SEAT obeying the plan (S4)" and no longer do.

## Resolution -- the DIRECTION is abandoned (operator ruling, 2026-09-21)

No code. `wontfix` is terminal-by-decision, and the decision is the direction's.

**The plan-governed entry seat is dropped from the imitative path.** The feature was built to cure
a lurch the corpus says we do not have: `tools/probe_hand_gap.py` puts master at 10.3 / 17.5 / 23.3
against Bach's 10.8 / 18.0 / 25.1 -- inside a semitone at every quantile, within-piece spread
included. The drain then measured both candidates against that target and found it **does not rank
them**: master sits slightly close at the top, the plan-driven version slightly wide at the bottom,
one to two semitones apart in opposite directions. Building to close that is chasing statistics,
not nice music.

What survives, and it is the real point: Bob has twice said unprompted that the gulf he hears is in
the LINES, not in how far apart the hands sit -- *"the two hands are being written against a shared
chord rather than against each other"* and *"the subject contains one conjunct step in ten notes
... the line has to be able to sing first."* That is W7's territory, and the effort goes there.

**Consequences.** The register campaign's last build item closes with this. #0466 was already
`superseded` into this finding and stays so. The branch `s/w5-entryseat` -- the built-and-measured
entry seat, whose own commit says "do not merge as built" because it moves every quantile 2-3
semitones WIDER -- is discarded with the direction; its tip was `0f499e8b` (parent `7f809165`),
recorded here so it is recoverable from the reflog until gc if the direction is ever revived.

`gap_q` stays in `data/mined/<slice>/register_frame.yaml`, mined and unread. That is now a
deliberate state, not an oversight: it is the measurement that proved the work unnecessary.
