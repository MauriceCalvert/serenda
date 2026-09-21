---
id: 515
slug: the-episode-span-still-claims-a-window-its-material-does-not-occupy
severity: medium
disposition: open
scope: planner.register_script_costs._material_span (the imitative EPISODE span), register_authority.md S3
rules: [L003]
blocked_by: []
---

# The episode half of the register plan is still the placeholder, so every entry/episode seam is measured between two different conventions

## Problem

#0514 replaced the imitative ENTRY span's authored reach with the line's own extent. The EPISODE
span beside it still takes `_DEFAULT_REACH = (2, 2)` through `fig_seat_window` -- a snap cushion for
a tiled figure cell -- so it claims `seat +/- 3` semitones whatever its skeleton actually sounds.

The two spans therefore disagree in two ways at once:

1. **Different candidate sets.** An entry's candidates are the octaves at which its line fits the
   hand; an episode's are the roots surviving the cell budget's doubled floor reserve. On the
   harpsichord's right hand in G major the entry offers `{55, 67, 79}` and the episode `{67, 79}`.
2. **Different home conversions.** The entry converts the frame's sounding-centre home through the
   line's own centre offset (`entry_line_seats.line_home_seat`); the episode uses
   `round(home_centre)` with the cell budget's `_reach_semitones(up - down) // 2`, which is 0 at
   (2, 2). The two homes differ by the line's offset -- 3 semitones for a typical subject.

Three semitones of home disagreement is enough to tip a choice between candidates twelve apart, so
the chain lands an octave apart at the seam and the ledger's reach row reports it.

## Measured

Twelve pieces, `invention` x C, G, Am, Dm x seeds 1000-1002, on the #0514 build:

| | count |
|---|---|
| pieces with at least one unprovable seam | 7 of 12 |
| `reach v? bar N: 12 > 10 (sequence_walk)` rows | **8** |
| `apex_supremacy` rows (#0516) | 6 |

Every reach row is exactly 12 -- one octave -- against the M4-mined bound of 10 for a sequence_walk
seam. They are all at an entry/episode boundary.

That the mismatch and not the entry side is the cause was measured directly: re-running the twelve
with the ENTRY span using the episode's home convention made both classes WORSE (apex 11, reach 10),
so the entry side is the honest one and the episode side is what is owed.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key Am --seed 1000 --out output\f0513 --no-pdf --mechanical
```

The `.trace` carries `R4 Ladder entry: 1 violations -- reach v1 bar 30: 12 > 10 (sequence_walk)`.
`G/1001` (bar 15), `Am/1001` (bars 7, 30), `C/1002` (bar 23), `Dm/1000` (bar 17), `Dm/1002` (bar 23)
and `G/1002` (bars 7, 32) are the rest.

## Why its own session

It is `register_authority.md` **S3, the episode path**, which the staging already puts before S4 --
and this measurement is why that order is right. An episode's realised extent is not its skeleton's:
the skeleton is the structural backbone and the certified arpeggios, exchanges and fills reach past
it, so an honest window needs the realiser's own reach, per rep, with the sequence's transposition
drift. `EpisodeSpec` carries what it takes (`skeleton` with per-voice pitch levels,
`repetition_count`, `transposition_interval`, `fragmentation_schedule`, `transform_schedule`), so the
work is well-posed; it is not small.

## Blocks

**S4 -- the entry seat reading the plan (#0466 / fingerprints W5).** Seating entries from a plan
whose neighbouring spans are still fiction would move every entry to a seat the episodes beside it do
not agree with, and the seam it must not lurch across is the one this finding measures. Do S3 first.

## PARTLY FIXED, and the first design REFUTED on the way (2026-09-21)

**What landed.** `planner/episode_band_seats.py`: an episode span's window is the width of the
band its renderers seat into (`EpisodeSpec.register`), carried to a chord-ROOT seat -- the entry's
space. `_material_span` and its `_DEFAULT_REACH` placeholder are gone from the imitative chain
entirely; the constant survives only for a figuration span's walk voice. Byte-inert: twelve
inventions identical to master by hash.

| | before | after |
|---|---|---|
| episode notes outside the window the plan claims | **65%** | **35%** |
| planned window width (median) vs realised span | 6 vs 9 | 12 vs 9 |
| apex_supremacy rows over twelve pieces | 6 | 5 |
| seam reach rows | 8 | 9 |

**The first design was built and refuted.** The obvious move was to give the episode the entry's
treatment: its window from its own MATERIAL, the skeleton transposed across its reps
(`transposition_interval * r + pl_offset`, cut to `fragmentation_schedule[r]`). Measured: median
width **5** semitones against a realised span of 9, and **63%** of notes outside -- no better than
the placeholder it replaced. **The skeleton does not predict an episode's register.** The
figuration does, and the figures are drawn at render time from a vocabulary the plan cannot
enumerate; what bounds them is the band. That is why the unit for an episode is the BAND and for
an entry the LINE, and the asymmetry is not an inconsistency.

## What is still owed, and it is not what this finding first said

The seam rows did not go away -- there are nine, and every one is still exactly 12 semitones. They
are no longer an artefact of two anchor conventions: both sides are root-anchored now, so each one
is a genuine octave disagreement between where the entry's plan wants its root and where the
episode's does. The entry's home is corrected for its line's centre offset (a subject sitting above
its root wants that root lower) and the episode's band is centred on its own seat, so the two pull
3 semitones apart on a lattice whose rungs are 12 apart. **That is #0466's lurch, now reported by
the plan instead of hidden by it** -- which is what a dark stage is for.

So the remaining S3 work is the real one: the register authority PLACES the episode's band and
`EpisodeSpec.register` derives from it, retiring
`episode_planner_register._compute_register` -- a second arc interpolation the authority exists to
replace. That moves notes and goes to the ear.

**And #0518 turned out to BE the rest of S3, not merely to precede it.** Apportioned the same day:
the certified arpeggio -- 330 of 356 apportioned episode bar-voices -- does not follow the band at
all. It seats itself between the voice's REALISED arrival and departure pitches, which is
`register_authority.md` S7's rejected alternative 5 by name, live since 2026-09-02 on its own ear
evidence. So placing the band better would move only the fallback; what S3 has to do is state that
same interpolation in the PLAN, from the DP chain's own seats. Read #0518 before taking this.

## Operator ruling 2026-09-21

**DO IT NOW -- state the live glide in the PLAN.** (The operator ruled against the recommendation
to park it; this is his call and it stands.)

The plan states where a linking passage SITS instead of guessing, using the seating Bob already
approved on 2026-09-02. So the episode's window becomes statable at plan time, which is what the
remaining half of S3 needs, and the octave jump between a statement and the link after it stops
being an accident of two seatings disagreeing.

REFUSED, so it is not re-proposed: letting the planner OVERRULE that seating. It would replace
something Bob settled by ear and put an ear-settled question back on the table.

Read #0518 before taking this -- it turned out to BE the rest of S3, not merely to precede it: the
certified arpeggio (330 of 356 apportioned episode bar-voices) does not follow the band at all, it
seats itself between the voice's REALISED arrival and departure pitches. The interpolation this
finding states in the plan must come from the DP chain's own seats, not from `all_notes`.

One design choice belongs to the session, not to the operator: the DP's window is per-candidate
while an interpolated band is per-TRANSITION (it depends on both neighbours' seats), so either the
window becomes transition-dependent or the episode takes the union of its endpoints' bands. Decide
it on a measurement and say which.

Consequence, accepted: notes shift slightly across all inventions; one blind listen after.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.

## STILL BLOCKED BY #0518 (2026-09-21) -- but its design question is now ANSWERED, and the 24% is confirmed as YOUR target

#0518's fix was built end to end, measured over twelve inventions and **refused by blind Bob**;
the code was reverted and the finding stays open. Read its new section before taking either. What
it settled, so neither has to be re-derived:

1. **The endpoints do NOT come from the DP chain** -- which is what #0518 proposed and what this
   finding repeated. The register script covers only genres declaring a `register_slice`
   (**duetto and sinfonia declare none** and the duetto renders the same carrier), and the DP
   chain holds entry and episode spans and **no cadence span at all** while 36 of 92 episodes run
   into one. The ADJACENT ENTRIES' planned lines answer both and are exact: the planned pitch
   equals the realised one in 184 of 184 closing seams and 112 of 112 opening seams.

2. **A cadence-adjacent episode must still be given a planned departure.** Dropping it -- the one
   option the plan admits today -- was built and the ear caught it: invention C/1000's bar
   27 -> 28 seam went +9 to +21 and Bob named it, *"The peak is not reached. It is teleported
   to."* With no planned target the episode lands wherever the previous entry left it, so the
   cadence seam is a coin flip; in the same read the OTHER cadence seam improved (+5 to +2) and
   he praised that passage. So the plan has to state a cadence's opening register -- cadence
   spans in the DP chain, or `CadenceSpec` stating a band the way `EntrySpec` does. **That is
   planner work and it sits on this finding's side of the line, not #0518's.**

3. **The 24% is YOURS.** The provenance fix leaves it exactly where it was -- 24% before, 24%
   after (certified arpeggio 29% -> 30%) -- because it changes where the carrier's interpolated
   band comes FROM, never its relationship to the band the plan claims. So this finding's
   falsifiable target survives intact and is the only thing left to move.

## UNBLOCKED: #0518 landed (2026-09-21)

`blocked_by` cleared. The episode carrier's band endpoints now come from the plan
(`driver_spans.planned_stamp_pitches`), so an episode's window IS statable at plan time -- the
prerequisite this finding was waiting on. It moved no note: the share of episode notes outside
the planned band is 21% before and after over six pieces, which is this finding's target and not
#0518's, exactly as #0518's Fact 4 said.
