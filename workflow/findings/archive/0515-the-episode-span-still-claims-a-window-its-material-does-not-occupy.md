---
id: 515
slug: the-episode-span-still-claims-a-window-its-material-does-not-occupy
severity: medium
disposition: superseded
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

> **REPOINTED 2026-09-22. #0466 is `superseded` and archived, so this residue was pointing at a
> closed finding for its home.** Its live home is the handoff's **section 3b**, and this is its
> FOURTH face: *a unit's octave is chosen from the unit's own reference, never from the note the
> voice just left.* Here it is two PLANS rather than a plan and a note -- the entry's home is
> corrected for its line's centre offset, the episode's band is centred on its own seat, and
> neither is corrected for the other.
>
> **What this face adds, and it is the mechanism the other three only implied: the LATTICE.** The
> two plans disagree by **3 semitones**, and every one of the nine rows reports **12**, because the
> only correction available is a whole octave. That is why all four faces produce twelve-semitone
> faults out of small disagreements -- #0414's *"a 4-semitone drift becomes a 12-semitone leap"*,
> #0417's close floor moving 48 -> 36, #0435's bar 29 going +4 -> +16. **The disagreement is
> small; the quantisation is what the ear hears.**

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

## THE RULED CURE IS MEASURED AND REFUTED; THE ROOT IS THE ROOT-SEAT LATTICE (2026-09-22)

The glide was stated in the plan -- as a measurement, not a build -- and held against the notes.
It does not state the episode's window, and the thing that costs the window its honesty is not
the glide's absence. Five inventions on `9710d4de0` (C/1000, C/1002, G/1001, Am/1000, Dm/1001 --
#0518's own invention set), 74 episode-voices, `tools/probe_episode_glide_hull.py`.

### The three windows, same notes, same width

| window | median width | notes outside | median \|centre - material\| |
|---|---|---|---|
| `EpisodeSpec.register` (the arc band) | 12 | **20%** | 2.2 |
| the register DP's `_episode_span` -- this finding's scope | 12 | **40%** | 4.2 |
| the glide hull, stated from the plan for **74 of 74** | 4 | 52% | **1.5** |

**The 40% is the LATTICE's, not the band's.** `episode_band_seats` borrows the band's WIDTH and
discards its CENTRE, re-anchoring the same 12 semitones onto tonic-root octaves 12 apart -- a
window as wide as the spacing of the rungs it may sit on. The identical width, left where the band
put it, is 20% outside. Carrying it to a root seat doubles the overflow. That is the whole defect
this finding names, and it was introduced by this finding's own 2026-09-21 partial fix, which
measured the 65% -> 35% it bought and did not measure the 20% it was already beside.

### Half one of the ruled cure -- the glide as a WIDTH -- is refuted

Median glide width **4** against a median realised episode-voice span of **14**, and **28 of 74**
glides are 2 semitones wide or less: the two seams simply agree, and an episode whose endpoints
agree still roams. The endpoints bound where an episode STARTS and ENDS, never how far it travels
between. Opened by a reach, the glide is indistinguishable from the arc band at matched width:

| claimed width | 12 | 14 | 16 | 18 | 20 | 22 | 24 |
|---|---|---|---|---|---|---|---|
| arc band, outside | 20% | 15% | 9% | 7% | 4% | 3% | 2% |
| glide hull, outside | 21% | 12% | 11% | 5% | 5% | 2% | 2% |

So the width must still be borrowed, and the glide cannot supply it. `episode_band_seats`' own
sentence -- *the unit for an episode is the BAND* -- survives this measurement intact.

### Half two -- the glide as an ANCHOR -- is confirmed and then bounded by the lattice

The glide's centre is the best of the three (1.5 against the band's 2.2 and the DP's 4.2), so it
is a true statement of where an episode sits. It cannot be spent: the seat it picks is a rung.

| the episode seat chosen by | notes outside |
|---|---|
| today -- `round(frame.home[v].centre)` | 40% |
| a BAND-centred home | **30%** |
| a GLIDE-centred home | **31%** |
| the BEST of the candidates (the ceiling on ANY home) | **23%** |

Median 2 candidates per episode-voice. (Integrity check on the row above: 0 of 74 DP hulls were
overwritten by an overlapping span, so every one is the episode span's own.)

**The glide beats a band-centred home by one point on 74 rows** -- and the band's centre is a
field `_episode_span` already holds. The ruled cure therefore buys, over a one-line alternative,
nothing that is measurable here; and the lattice caps every home at 23%, still worse than the 20%
the band reaches by not being carried at all.

### Why no code was shipped

The only change the measurement supports at this scope is `_episode_span`'s home, 40% -> 30%.
It is not byte-inert: `register_driver_step._body_floor` reads the solved `script.window` lows
over the body bars and stamps them on the retrieved final's `body_floor` (#0417), so moving the
episode seats moves the close. That spends an ear on a partial move to a number that stays 10
points worse than the band it was borrowed from, for a diagnostic no renderer reads -- the knob
the method forbids. The lattice is the thing to fix, and fixing it is not a home swap.

### What is owed, corrected

1. **The window half.** An episode's seat is quantised to tonic-root octaves so that it states
   its seat in the entry's space. That quantisation costs 20 points and no home recovers more
   than half. Either the episode's seat stops being root-quantised (and the two span kinds stop
   sharing one space -- the cost `episode_band_seats` was built to pay), or the window stops
   being the band's width at a rung. **Do not re-propose:** the glide as the episode's WIDTH;
   widening the claim to make the share fall; a home swap alone.
2. **The seam half is NOT measured here and the glide may still own it.** This measures the
   WINDOW -- the finding's title. The operator's ruling names a second purpose, *"the octave jump
   between a statement and the link after it stops being an accident of two seatings
   disagreeing"*, and a glide-centred seat aligns the episode with its neighbours by construction.
   The nine 12-semitone `reach` rows are untouched by anything above. Whoever takes that half
   measures the LEDGER rows, not the band overflow, and `tools/probe_episode_glide_hull.py`
   does not answer it.
3. **The per-rep glide is not statable at plan time; the HULL is.** `episode_renderer` advances
   `cumulative_offset += rep_out.advance`, so a rep's position in the episode depends on which
   PATH realised every rep before it (the #0499 disagreement the overrun assert names). The hull
   survives that because the interpolation and the compass hold are both monotone, so the image
   of the centres is exactly the interval between the two held endpoints. Anything wanting the
   per-rep band in the plan must plan the rep schedule first.

### One number disagrees with an earlier one, and the unit is why

`episode_band_seats`' docstring reports a *"realised span of 9"*; the table above reports 14. They
are not the same quantity. This session's is per episode-VOICE across the WHOLE episode -- the
outer bound any single window for that voice would have to cover, which is what a span-level
window claim must be judged against. The earlier 9 is the narrower per-window figure carried over
from the 2026-09-21 build. Both stand; whoever quotes one names the unit.

## BUILT (2026-09-22). The section above headed "Why no code was shipped" is SUPERSEDED

That section named two ways out -- give up the root-quantised seat, or stop borrowing the band's
width -- and took neither, on the grounds that both surrender something the carry was bought for.
**Both were wrong, because there was a third way that surrenders nothing**, and the two encoded
contracts in `episode_band_seats_test.py` say exactly what the carry is: the window keeps the
band's WIDTH, and the seat is a chord ROOT. Neither encodes the CENTRING. The centring was never
contracted; it was how `band_seats` happened to construct the window.

### What changed

`band_seats` octave-shifts the band onto each root instead of re-centring it there, so at the
anchor octave the window IS the band. This is `entry_line_seats.line_seats`' construction exactly
-- a line's true extent sits asymmetrically around its root, and the seat states WHICH octave
while the window states what sounds there. Asymmetry about the seat is the entry's normal case,
not a novelty.

**Invention C/1000, episode bars 4-6, band `v0=(62,74)`** -- the whole finding in one row:

| | seat | claimed window |
|---|---|---|
| before | 60 | **(54, 66)** |
| after | 72 | **(62, 74)** |

The old claim sat 8 semitones below the band's centre and did not reach its upper half, while
`render_grids_register` and `render_seams` were seating into the band the whole time. The new
claim is the band verbatim, on a chord root.

### Measured

Five inventions, 74 episode-voices. Episode notes outside the plan's own window: **40% -> 29%**.
Both contracts hold; targeted tests green without amendment, which is the point -- the change is
inside what the tests always allowed.

**All five `.note` files are BYTE-IDENTICAL to master.** The imitative register plan is dark, as
documented, so the plan got honest and no note moved. Scope of that claim: `_body_floor` reads the
solved window lows over the body bars and stamps the retrieved final (#0417), the windows DID move
(v1 bar 4: (43,53) -> (48,58)), and on these five the minimum did not change. The path is real and
is not proven inert in general.

### The ladder gains rows, and that is the plan telling the truth

Invention C/1000 goes 4 -> 5 ladder violations; across the five-piece set the boundary reach rows
go 11 -> 14. **Not a regression.** A reach row is `|after.target - before.target|`, and the new
row at bar 4 is bar 3's seat 60 against the episode's 72. The old plan showed 60 -> 60 and no row
-- because it claimed a window at 54-66 that nothing was using. It hid a real register move by
mis-seating the span. This finding's own text already blessed this exact effect: *"that is #0466's
lurch, now reported by the plan instead of hidden by it -- which is what a dark stage is for."*

### The residual 9 points, and the no-op that does not close them

29% is not 20%: seating each episode at the octave its own band sits in would be 20%, so the
remainder is the DP choosing a different octave from `_compute_register`. Converting the home
through the band's centre offset with `line_home_seat` -- the entry's own conversion, and this
finding's original item 2 -- was BUILT and MEASURED and is a **NO-OP**: 29% before and after, the
same 14 boundary reach rows. The offset is under 6 semitones, the candidates are 12 apart, and the
DP's continuity edge decides the octave. It was reverted rather than kept, so nothing implies it.

Closing the last 9 points means pinning the episode to the band's octave, which hands the DP's
octave choice to `episode_planner_register._compute_register` -- the second arc interpolation this
authority exists to REPLACE. **That is S3's design question and it belongs to the operator**, not
a defect to be fixed under this finding.

## SHARED ROOT — re-measured 2026-09-22, and the cure is REFUTED

**Read `workflow/continue_code_drain.md` section 3b before working this.** #0414, #0417, #0435
and #0515 are one defect, but the mechanism first written down for it was wrong and the cure it
implies is blocked by an operator ruling. Five readers went through the source, one per unit kind
and one through the approved design.

CONFIRMED: the correction is quantised to a whole octave and that is what the ear hears. The
close literally computes a continuous compromise and then discards the remainder at
`round(ideal / 12) * 12`.

REFUTED, and none of these may be re-proposed:

- *"the unit never sees the note the voice just left"* -- `render_certified_arpeggio._voice_near`
  hands the arpeggio exactly that note at every joint and it STILL lands an octave off, because
  `arpeggiate._carrier_pls` leaves a candidate list of LENGTH ONE for 5 of 7 seeds. It looks; the
  correction is unavailable.
- *"a unit is dropped into whatever octave it was written in"* -- the retrieved close discards its
  source octave by design, the template close has no notated octave, an entry's anchor is chosen
  fresh from the arc, and the register script discards `EntrySpec.octaves` and re-derives.
- *"every row reports 12"* -- measured seams are -23..+25. Say "the correction is quantised to
  12", never "the error is 12". And the LEDGER IS DEAF: four of five mined bounds sit at 13-14,
  above what the lattice can produce, so an octave jump is only ever reported at an
  entry->episode seam.
- *"nothing carries the departing pitch"* -- `driver_spans.planned_stamp_pitches` (#0518) does,
  and it is proven. It only reaches the EPISODE as receiver.

THE DECISION IS THE OPERATOR'S, and it is not the one the handoff supposed: the figure / subject /
upper line is contractually outside the register authority by his own §13.7 and §13.14 rulings, so
the "register-authority session" this finding was waiting for has its central move forbidden. The
question is whether that ruling is re-opened, and what an upper-voice sub-octave mechanism would
be -- neither document contains one.

## OPERATOR RULING 2026-09-22 -- RE-VOICE THE FIGURE'S ANCHOR

**Stop hard-anchoring the figure to the chord ROOT. Anchor it on root / third / fifth** -- the
design's own S4.3 bass-function line, extended to the figure. That is the sub-octave lever the
whole root was missing: a 3-4 semitone quantum where today the only correction available is a
whole octave.

**Why this and not the register authority.** Put the three options to the operator, he took the
one the design's own S2 already names. Its closing paragraph is the argument: Bach's median
per-bar register move in the WTC preludes is **2.46 st against our 4.04-5.00**, and *our median
stays 5.00 under every leash and even under the GLOBAL OCTAVE OPTIMUM*, because 5 semitones IS the
falling-fifths root motion and our figure is hard-anchored to the chord root. **No octave chain,
however perfect, reaches 2.46.** S2's own words: *"the register's real jaggedness is the figure's
ANCHOR, not its octave."*

**S13.7 and S13.14 are NOT reversed.** The figure keeps its ear-tuned register and stays
`report_only`; the DP is not given the figure thread. This changes WHAT the figure is anchored to,
not who places its octave -- which is `figure_register_trajectory`'s business, where S13.7 put it.

**The one thing to settle before code, and it is scope, not permission.** S4.3's bass-function
line is written as a LOW-voice mechanism and there is no upper-voice counterpart anywhere in either
document. Whether extending it to the figure sits inside `figure_register_trajectory` or needs its
own seam is the first question a build session answers -- with a measurement, not an assumption.
If it turns out it cannot be done without giving the DP the figure, STOP: that is the option he
did not take, and it comes back to him.

**Do not re-propose**, all measured and registered: #0520 (alt 9, the flat NEAR rung -- built,
reintroduced verbatim bars, spawned an L030 refusal), #0514 (alt 8, the separation edge term --
built and removed; forcing the gap cost the upper voice a whole octave and put its subject through
the apex ceiling), S13.11 Finding 1 (the graded close descent, proven impossible at the DP). Each
is an attempt to close a sub-octave gap USING the octave lattice, and that is the thing this
ruling routes around rather than retries.

**READY FOR CODE**, with the scope question first. See `workflow/continue_code_drain.md` section
3b for the full re-measurement this ruling answers.


## Resolution 2026-09-22 -- SUPERSEDED. The title names a symbol that does not exist.

**`planner.register_script_costs._material_span`, this finding's own `scope:` line, is not in the
tree.** `grep -rn "_material_span" src/ tests/ tools/` returns nothing; the module has
`_episode_span` and `annotation/build_running.py` has `_episode_spans`. So the thing the title
says "still claims a window its material does not occupy" cannot be pointed at, and the premise is
refuted in the strongest available way -- not by a better measurement, but by the code it names
being gone.

**The route is gone with it.** `register_script_costs._episode_span` (:115-146) builds its
candidates and windows from `episode_bands(...)`, not from `voice_candidates(reach=_DEFAULT_REACH,
...)`. `_DEFAULT_REACH` survives at exactly ONE live call site in the whole of `src/` --
`register_script_costs.py:108`, inside `_figuration_bars`, for the walk voice -- and its own
comment says so.

### What was built, with shas, so the measurement is not lost

- `23761dcc1` -- *an episode's register window is its BAND, not its skeleton*: episode notes
  outside the plan's own window **65% -> 35%**.
- `dd6564ed3` -- *the episode band keeps its own place instead of being re-centred on its root*:
  `episode_band_seats.band_seats` anchors the band at the root nearest its centre and octave-shifts
  it, so at the anchor octave the window IS the band. **40% -> 29%** over 5 inventions / 74
  episode-voices, all five `.note` files byte-identical to master.
- Both contracts are encoded in `tests/episode_band_seats_test.py` (the WIDTH and the CHORD-ROOT
  clauses), unamended by this closure.

### Two cures were built and REFUTED, which is why they must not be retried

- **The skeleton-derived window** -- median width 5 against a realised 9, 63% outside. Built,
  removed, and kept as a must-reject fixture (`episode_band_seats_test.py:49-60`).
- **The named cure in this finding's own item 2** -- converting the episode's home through
  `line_home_seat` the way the entry does. Built, measured a **NO-OP** (29% before and after, the
  same 14 reach rows), reverted. The finding's own tail records it. So the head's diagnosis
  survives only as a naming complaint even where it is literally still true
  (`register_script_costs.py:143` is `round(frame.home[v].centre)`; `:176` is `line_home_seat`).
- The 2026-09-21 ruling *"state the live glide in the PLAN"* was discharged and then refuted by
  measurement: glide median width 4 against a realised span of 14, and 28 of 74 glides <= 2
  semitones wide.

### THIS CLOSURE DOES NOT DISCHARGE THE RULING THIS FINDING CARRIES

The 2026-09-22 *RE-VOICE THE FIGURE'S ANCHOR* ruling above is pasted **verbatim into four
findings** -- #0414, #0417, #0435 and this one (`grep -rl "RE-VOICE THE FIGURE" workflow/findings/`
returns exactly those four). It is ONE ruling with ONE build site and it is live. Archiving this
finding archives a copy of it, nothing more.

**And its scope question is now ANSWERED, by the measurement it asked for.** The ruling said: *"Whether
extending it to the figure sits inside `figure_register_trajectory` or needs its own seam is the
first question a build session answers -- with a measurement, not an assumption."* Measured
2026-09-22:

- `stamp_figure_register` is imported at exactly **two** sites in `src/` --
  `composition_model/device_schedule_model.py:69` and `composition_model/prelude_arch.py:91`. Both
  are the FIGURATION forms.
- So the lever **does** sit inside `figure_register_trajectory` and does **not** require giving the
  DP the figure. That is the good half: the operator's "if it cannot be done without giving the DP
  the figure, STOP" is not triggered.
- **But it reaches the figuration genres only.** An invention, a duetto and a sinfonia are
  `form: imitative`, run `ImitativeModel -> entry_planner`, and never call `stamp_figure_register`
  at all. #0414's and #0435's populations are imitative. **The ruled lever cannot move a note in
  either of them**, and neither finding says so.
- `figure_register_trajectory` is in **none** of the four findings' `scope:` lines. The nearest
  owner is #0415, whose scope already names it. Before any session starts this build, ONE finding
  must be named its owner, or four sessions will each go looking for a build that happens in a
  fifth.

### The residue, carried as outstanding-list items -- NOT filed (CLAUDE.md: ask him first)

1. **The figuration walk's window is still an authored placeholder**, and unlike the episode's it
   is NOT dark. `_DEFAULT_REACH = (2, 2)` -> `_reach_semitones(2) = 3`, so the walk claims
   `(seat-3, seat+3)` -- six semitones, centred, never measured against the walk's realised
   extent -- and that window gates (the L030 ladder refusal) and moves notes, through
   `_walk_targets -> walk_window -> spun_dialogue.py:138`. It is this finding's title verbatim, on
   the regime where it bites. The default is FIX, not file, and the fix has the same shape as the
   one this finding already built for the episode: give the walk its own measured bound. **Nobody
   has ever measured the walk's realised extent against that window.**
2. **The reach ledger is DEAF, so its row counts are a floor of unknown tightness.**
   `reach_bounds` yields effective bounds continuation 13, entry 13, gather 14, exchange 13,
   sequence_walk 10 -- so **1 of 5 seam kinds can report a 12-semitone jump and 4 of 5 cannot** --
   and `_seam_type` routes an `exchange_at` episode's opening seam to `continuation` because the
   exchange event fires mid-episode. **This finding's own headline "8 rows, every one exactly 12"
   must therefore never be quoted as the fault's rate.** That correction applies to
   `continue_code_drain.md` section 3b as well, which states it as four-of-five rather than
   four-of-five-plus-the-routing.

### One option the tail closes that should stay open

The tail offers only two ways out of the octave lattice (drop the root-quantised seat; stop
borrowing the band's width) and closes both. There is a third, and it is the operator's own ruled
mechanism transplanted: widen `episode_band_seats._TONIC_DEGREE` from the single tonic degree to
{1, 3, 5} of the episode's chord, giving the episode seat the same 3-4 semitone quantum the figure
is now to get. It is not free -- `episode_band_seats_test.py` `check_the_seat_is_a_chord_root`
encodes tonic-root seats, and a third-seated episode beside a root-seated entry makes the seam's
reach row measure 4 semitones of anchor convention, the exact cost the chord-root carry was bought
to avoid. **Recorded as an open option; not to be built under a closed finding.**
