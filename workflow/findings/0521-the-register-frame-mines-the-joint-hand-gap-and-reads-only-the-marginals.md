---
id: 521
slug: the-register-frame-mines-the-joint-hand-gap-and-reads-only-the-marginals
severity: high
disposition: open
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
`gap_q`. A register plan that governs the entry seat must reproduce p10/p50/p90 within about a
semitone; master does, and #0520's build does not.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --out output\f0521 --no-pdf --mechanical
PYTHONPATH=. .venv\Scripts\python.exe tools\probe_hand_gap.py f0521
```

Compare against `data/mined/inventions/register_frame.yaml`'s `gap_q` rows.

## Why its own session

It changes what the register authority is FOR on the imitative path: from placing two voices to
placing a relationship. That is the event chain, it moves notes in every imitative genre, and it
has a measurable target for the first time.
