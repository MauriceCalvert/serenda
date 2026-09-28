---
id: 520
slug: the-invention-cannot-hold-the-hand-gap-the-ear-asks-for
severity: high
disposition: superseded
scope: planner.entry_seat_plan / entry_seat_ladder / entry_seat_assign (S4, on branch `s/w5-entryseat`, UNMERGED), register_authority.md S4, #0466
rules: [L003, L025]
blocked_by: []
---

# The entry seat now reads the register plan — and three blind reads say the plan's own spacing is the fault

## What was built

`register_authority.md` S4, the item #0466 and fingerprints W5 have been blocked on: the entry's
register is ONE decision for the pair, taken at plan time from the solved register script, instead
of the candidate that renders with the fewest faults.

- `entry_seat_plan` solves the span chain as soon as the entries are placed and the episodes
  planned -- before the harmonic grid, which is built from the notes the seated entries sound, so
  a seat that waited for it could never be a seat input.
- `imitative_spans` states the fixed point: PLACE, fill, solve, SEAT. An entry's placement does
  not depend on its seat, so the second pass places identically, and it asserts that rather than
  assuming it.
- `entry_seat_ladder` / `entry_seat_assign` realise it: the plan's chosen octave first, then the
  other octaves the line still fits the hand in.

**It is on branch `s/w5-entryseat` and is NOT merged.** It changes the invention's texture, three
blind reads refused it, and the question it leaves is the operator's.

## Measured over twelve inventions (C, G, Am, Dm x seeds 1000-1002)

| | master `4e8a6896` | S4, one rung | S4, ladder (built) |
|---|---|---|---|
| development entries seated on the plan's own octave | 70% | **100%** | 79% |
| bars that repeat an earlier bar verbatim, both hands | 46 | 76 | **0** |
| mean gap between the hands (median pitch per hand per bar) | 18.6 | 21.9 | 21.9 |
| pieces with a checker error | 2 | 2 | 2 (the same two) |
| every other genre | -- | byte-identical | byte-identical |

The FIRST build took the plan's octave and nothing else. It seated every entry exactly where the
plan asked -- and left the seat ledger nothing to spend, so two entries alike in (key, treatment,
lead) rendered note for note identical: five verbatim bars on invention C/1000 where master had
none. Blind Bob decided against it on exactly that: *"A return has to be EARNED; this one is a
copy instruction."* The ladder is the rebuild from his objection (#0464's precedent: the ranking
is settled by Bob, not by the first design), and `entry_seat_ladder.seat_rank` states the policy
-- quality first (L021), then an unspent seat, then the plan.

## The three blind reads, and what they agree on

All three NOT FIT. Each read `.note` + `workflow/bob.md` and nothing else; none was told what it
was reading or that anything had changed.

| | master | S4 one rung | S4 ladder |
|---|---|---|---|
| Bob's own mean hand gap | 18.65 | (not measured) | 19.74 |
| his median | 19.00 | -- | 20.75 |
| bars where the hands' compasses overlap | 1 of 36 | -- | **0 of 36** |
| crossings in the whole piece | 0 | 0 | 0 |

- **On master:** *"the two hands are being written against a shared chord rather than against
  each other. Every symptom follows from that one fact -- the 70% arpeggiated motion, the 32%
  octaves, the permanent register gap, the absence of a single crossing."*
- **On the one-rung build:** *"mean separation 21.4 semitones, never a crossing, 46% of the time
  beyond two octaves. The left hand is not a second voice; it is a floor the right hand never
  comes down to."*
- **On the ladder build:** *"across 37 bars the two hands never once occupy the same register,
  which makes 85% of the sounding harmony an octave or wider and reduces a third of it to a single
  pitch class ... **Fix the register relationship first: it is the fault that produces the others,
  and bar 33 already shows you what the remedy sounds like.**"* And the remedy, measured by him:
  *"The piece proves it at bar 33 by moving the right hand down an octave, closing the median gap
  from 26 semitones to 14, at which point it immediately sounds like two parts."*

## The arithmetic that makes this the operator's call

An entry's seat is an OCTAVE. The two hands' gap can therefore only move in twelves. The register
frame's own mined homes for the harpsichord are v0 71.6 and v1 56.1 -- **15.5 semitones apart** --
and the achievable realised gaps at the two neighbouring rungs are about **8.5 and 20.5**. The
target the frame itself names is exactly between them and is unreachable.

That is why:

- master's 18.6 is a MIX -- some entries at the near rung, some at the far one -- whose mean lands
  near the frame's 15.5 while the gap lurches from bar to bar. That lurch is #0466.
- a consistent plan must pick one rung, and 20.5 is what it picks (the far rung is nearer each
  voice's own home). Bob calls that "a floor the right hand never comes down to".
- the near rung would give about 8.5, which the first read already flagged where it occurred:
  *"the hands come within a hair of each other while nothing at all is happening below"* (bars
  16-18, the one place the current plan does seat them close).
- Bob's own remedy, 14, **is not a rung**. It is between them.

**So "keep the gap between the hands steady" -- the sentence #0466 is built on -- is unreachable
by construction.** The gap must alternate. The defect is not that it alternates; it is that it
alternates for no reason. The replacement statement is that the alternation must be MOTIVATED --
which is the register authority's own `RegisterEvent` concept, unused on this path
(`DPSpan.event_target` has no production caller at all).

## What is owed, and from whom

**From the operator, a ruling, and it is taste not correctness:**

1. Does the pair seat at the NEAR rung (hands about 8.5-14 apart, the right hand in the tenor at
   many entries -- what Bob's bar 33 demonstrates and what #0464's first exposition design was
   REFUSED for, "a tenor statement") or the FAR one (about 20.5, what the plan picks today and
   what all three reads criticise)?
2. Or does the alternation stay, planned rather than emergent -- the hands closing at the
   arrival and opening at the peroration, as a register EVENT?

**Before that ruling, do not tune the number.** Bob named 14 in one read; the frame's mined homes
name 15.5; neither is reachable, and fitting the seat to either would be a knob (way_of_working's
named reflex) dressed as a measurement.

**Worth landing regardless, if he wants it:** the ladder build eliminates 46 verbatim bars across
twelve pieces, which Bob named in all three reads, and costs 1.1 semitones of mean spacing by his
own measurement. That trade is also his.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --out output\f0519 --no-pdf --mechanical
```

On master, the `.trace`'s `R2 Register bar N` lines give the plan and `L2d Entry bar N:
octaves=` what the entry took; they disagree at 30% of development entries. On
`s/w5-entryseat` they agree at 79%, and the surviving 21% are where the seat ledger stepped off
the plan's rung rather than repeat a bar.

## The NEAR rung was built and is REFUTED -- the ruling is now two options, not three

Rather than leave the choice open, the near rung was implemented and measured: a co-equal node term
in the register DP pricing `|line-centre gap - 14|`, 14 being the distance blind Bob named as the
point where a two-hand texture "immediately sounds like two parts". It is dominated on every axis
that matters and it **spawned a refusal**:

| over twelve inventions | master | ladder (built) | near rung |
|---|---|---|---|
| mean hand gap | 18.6 | 21.9 | **20.2** |
| verbatim bars, both hands | 46 | **0** | 3 |
| pieces that compose at all | 12 | 12 | **11** |
| entries on the plan's own octave | 70% | 79% | 77% |

`invention C/1001` **refuses**: *"Episode free tail at bar 31: the directed tail could not be
co-optimised as a clean two-voice texture -- the joint pair solve was infeasible even at a full-
octave follower knot window"* (L030). That is the coupled space answering: **closing the hands
crowds the two voices until the episode's counterpoint cannot be solved.** It is also the first
follow-on fault, which ends the attempt (way_of_working).

And it does not even buy the spacing -- 20.2 against master's own 18.6. The near rung is not
reachable often enough to matter, because the counter-line frequently does not fit the lower hand
an octave up; the DP takes the nearest rung it can, which is usually the far one anyway.

**So the ruling is between two options, and the first is now the only one with evidence behind it:**

1. **A planned ALTERNATION** -- the hands close at an arrival and open at the peroration, as a
   register EVENT. `DPSpan.event_target` is the field built for exactly that and has no production
   caller at all, so the frame's apex and gather pull nothing. This is the option the arithmetic
   points at (the gap cannot be held, so it must move for a reason) and the one the near-rung
   experiment does not touch, because an event opens the hands where the counterpoint has room and
   closes them where it does not.
2. **Keep the far rung** -- merge the ladder build as it stands, trading 46 verbatim bars for 1.1
   semitones of extra mean spacing, and take the alternation later.

What is NOT on the table any more: a flat near rung, and tuning the constant. Both were built.

## VERDICT: do NOT merge this branch as built (#0521, same day)

The ruling this finding asked for is withdrawn, because the corpus answers it. `gap_q` in the
slice's own mined artefact -- loaded and read by nothing -- records Bach's per-bar inter-hand
distance, and on the same basis:

| | p10 | p50 | p90 | spread |
|---|---|---|---|---|
| Bach, 15 two-part inventions | 10.8 | 18.0 | 25.1 | 13.9 |
| **master** | **10.3** | **17.5** | **23.3** | **12.5** |
| this branch (ladder) | 13.4 | 21.0 | 29.3 | 15.1 |

**Master already reproduces Bach's whole distribution to within a semitone at every quantile.
This branch moves every quantile 2-3 semitones wider.** It degrades the one thing it was built to
improve, measured against the corpus rather than against an intuition, so it does not land as it
stands. The near-rung variant is refuted above; the far rung is this table's third row.

**What IS worth keeping, and belongs to the seat LEDGER rather than to the register plan:** the
ladder eliminated 46 verbatim bars across twelve pieces. That came from giving
`entry_seat_ledger` a candidate set with room in it, not from the plan's target, and it can be
taken on its own -- widen the historic grid's reachable seats (the `pl_anchored_octaves` +/-7
clamp is what collapses 36 candidates to one to four, #0466) and leave the seat where the fault
ranking puts it, since that is where Bach's distribution is.

**And the real work is #0521:** the frame mines the JOINT gap and the DP places each voice from
its own MARGINAL. Two marginals cannot reproduce a joint distribution, which is exactly why the
fault-ranked grid lands on `gap_q` by accident and a plan built from marginals does not. That
finding carries the falsifiable target (`tools/probe_hand_gap.py`) this one never had.

The branch stays for its mechanism -- `entry_seat_plan`, the PLACE-fill-solve-SEAT fixed point,
`seat_rank` -- which #0521's work will want. It is not a candidate for merge on its own.

## Resolution

**superseded, 2026-09-28.** The build was discarded with the direction (#0521 `wontfix`), and its
measured harm is `register_authority.md` rejected approach 9. This file existed only on the rescue
branches `rescue/0520-entryseat` (tip `0f499e8b1`) and its earlier sibling; both were deleted
2026-09-28 under the ruling that parked work is addressed or deleted, never archived, and the file
was brought to `master` first so the citations resolve. The mechanism the branch kept "for #0521"
(`entry_seat_plan`, the PLACE-fill-solve-SEAT fixed point, `seat_rank`) went with it: #0521 is
closed, so no owner will harvest it. The one keepable result -- the seat ledger's candidate room
took verbatim bars from 46 to 0 -- is recorded in `fingerprints_w5_register.md`.
