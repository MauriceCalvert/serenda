---
id: 500
slug: the-stretto-follower-is-cut-at-the-barline-after-two-notes
severity: high
disposition: open
scope: the stretto entry's realisation (planner.entry_planner / entry.entry_renderer), W2's exhibition ledger
rules: [L030]
blocked_by: []
---

# The exhibition ledger claims a stretto the notes do not sound: the follower is cut at the barline

## Problem

Invention C/1000 at `intricacy: grail`, drawn subject `prize_C_24_1000` -- a row certified strettable
against itself AND against its own mirror. The plan fires the device and records it:

```
L1 Exhibition: [inversion@None bar 13, stretto@1/2 bar 33]
L2d Entry bar 33: treatment=stretto cause=peroration combination=1 delay=1/2 octaves={1: 3, 0: 4}
```

The LEADER sounds in full: voice 1, bar 33, `C3 D3 | E3 C3 G3 G3 | G3` -- the subject, one bar.
The FOLLOWER enters at the planned half-bar delay and then stops:

| | planned | sounded |
|---|---|---|
| bar 33 beat 3 | C (crotchet) | C4 crotchet |
| bar 33 beat 4 | D (crotchet) | D4 crotchet |
| bar 34 beat 1 | E, C, G, G (semiquavers) then G | D4, F#4, A4, F#4, D4 ... a D major arpeggio |

**The follower sounds the subject's first two notes and is cut at the barline.** Its entry spans
exactly the remainder of the leader's bar -- the delay, 1/2 -- instead of running its full
subject length into the next bar, which is what a stretto at a half-bar delay IS.

So no two statements of the subject ever overlap for more than two notes, in a piece whose whole
point was that its row could. Blind Bob, reading the notes with no context (2026-09-20):

> The nearest approach is bar 33 beat 3, where the upper voice enters C4-D4 against the bass's
> subject already in progress. **It survives two notes.** ... No statement of the subject overlaps
> another.

## Why it matters

This is L030's certify-on-deploy read from the other end: the row certifies a capability, the plan
schedules it, the ledger reports it FIRED, and the surface does not carry it. Every reader
downstream -- the trace, W2's exhibition attestation, and anyone measuring whether a genre exhibits
its devices -- is told a stretto happened. It did not.

It also explains a result that has now survived three independent blind reads: the invention has
never once been heard to stretto (#0496; Bob on `subject_C_7_411`, "nowhere in 37 bars do two
statements of the subject sound at the same time"; Bob here). #0497 assumed the cause was the
MATERIAL -- that the drawn rows could not stretto. That half is real and is fixed. This is the
other half, and it is in the deployment: **even a row certified for stretto does not get to sound
one.**

## What this is NOT

Not the subject's static tail (#0497's screen) and not #0498's joint stall -- those govern whether
a fired device is AUDIBLE. This governs whether it is sounded at all, and it would truncate a
perfect subject just the same.

## Repro

The piece was composed with the invention at `intricacy: grail`, which is REVERTED; the row is
pinnable on master and the pin reproduces it exactly (it bypasses the pool, not the realiser):

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --subject prize_C_24_1000 --out output\f0500
```

37 bars, 0 errors. Read bars 33-34 of the `.note` against the `L2d Entry bar 33` line of the
`.trace`. The inversion at bar 13 is by contrast sounded in FULL -- voice 1, `G3 F#3 | E3 G3 C3 C3
| C3`, the subject's exact diatonic mirror with its rhythm, in the arrival key -- so the entry
machinery can place a whole derived statement; it is the stretto's second voice that is clipped.
