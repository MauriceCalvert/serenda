---
id: 435
slug: lower-led-entry-seats-its-countersubject-by-a-plunge
severity: medium
disposition: open
scope: planner.entry_planner_lines, planner.entry_planner_build
rules: [L004]
blocked_by: []
---

# A lower-voice-led entry seats its countersubject from the lead's first pitch alone

Filed 2026-09-16 by the #0408 session, which was asked to attribute the plunges Bob heard in duetto G/1005
outside the exposition. They are not the exordium dodge #0408 fixed: that function never runs for a development
entry. They come from the entry planner, and the same shape recurs in other pieces.

## Problem

When the LOWER voice leads a development entry (trace `L2 Entry bar N ... voice=1`), the upper voice sounds the
countersubject above it. The planner seats that line from the lead's opening pitch and nothing else, so:

- **the upper voice plunges into it.** The countersubject's first note is anchored a sixth (then an octave, a
  tenth...) above the lead's first note, wherever the upper voice was a moment before. A countersubject that climbs
  (G/1005's spans 13 diatonic steps) is seated low to leave it room, so the upper voice falls up to two octaves
  across the barline;
- **under an inversion it opens BELOW the lead**, a minor third under it -- the shape #0408 removed from the
  exposition, reached here by another path.

## Evidence (verified from the `.note` and `.trace`, master `e28a6a72` plus #0408, byte-identical outside bar 2)

duetto G/1005 (Bob, blind: "when the top takes that figure, it must plunge across the barline to start low"):

| entry | treatment | upper voice into the entry | the lead opens on | upper voice under the lead |
|---|---|---|---|---|
| bar 6 | statement | B4 -> B3 (-12) | D3 | no |
| bar 12 | statement | F#5 -> B3 (-19) | D3 | no |
| bar 18 | inversion | B4 -> F#3 (-17) | A3 | **yes, a minor third** |
| bar 24 | statement | A5 -> D4 (-19) | F#3 | no |
| bar 30 | inversion | D#5 -> G#3 (-19) | B3 | **yes, a minor third** |
| bar 36 | inversion | D#5 -> B3 (-16) | D4 | **yes, a minor third** |
| bar 42 | statement | B4 -> B3 (-12) | D3 | no |

Across the whole confirming batch of the #0408 session (duetto G 1000-1008 less 1004, invention C 1000-1004,
invention Am 1000-1003: 105 lower-voice-led development entries in 17 pieces; main checkout
`output\pruned_worktrees\f0408-exordium-crossing\f0408\scan_lower_led_entries.py` and `.out`): the upper voice falls an octave or more into 12 of them, in
six pieces (G/1005 x7; G/1000 bar 43, -14; G/1007 bar 6, -12; G/1008 bar 42, -12; C/1002 bar 34, a stretto, -12;
**Am/1003 bar 6, A5 -> A3, -24**), and opens under the lead in 3 (all G/1005's inversions).

## Root (from source)

- `planner.entry_planner_lines._fit_and_assign`: for the non-lead voice, `cs_above = voice < lead_voice` and the
  target is `lead_first_pitch + cs_anchor`; `pl_anchored_octaves` ranks octaves by band-cap excess, then distance
  of the first note to that target. Nothing reads the upper voice's own arrival pitch (the seam INTO the entry), and
  nothing keeps the order: under an inversion the lead's first note is the MIRROR's, and a cap-excess win can put the
  countersubject's first note below it.
- `planner.entry_planner_build._search_anchor_grid` renders the `CS_ANCHOR_CANDIDATES` grid (9, 12, 16, 7, ...) and
  keeps the best by (errors, deep inversions, warnings, crossing count, muddy count). It DROPS `voice_crossing` from
  the tally for every development entry (the #0318 exemption), so a crossing is only a tiebreaker after warnings,
  and a seam leap is priced by nothing.

## What it touches, and what it does not

- #0408 fixed the same seat shape in the EXPOSITION (the exordium dodge now keeps a shared-body pair's order). This
  path never calls that dodge.
- #0368 owns the inversion entries' VERTICALS (CS1 sounded against a mirror it was never certified with). This
  finding is their register SEAT, at the same bars; the two fixes meet in `_fit_and_assign` and must not collide.
- #0318 exempted development-entry crossings as idiomatic on Bob's 2026-08-23 read. The #0408 corpus measurement
  says Bach's two-voice OPENINGS never cross (21 movements, 1,035 verticals), and #0358 measured whole two-part
  inventions crossing at 0.1% of shared attacks, never deeper than 4 semitones. Whether a development entry may open
  under its lead is therefore a ruling to revisit with the operator, not a design choice for the fix session.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key G --seed 1005 --no-pdf --out <dir>
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key Am --seed 1003 --no-pdf --out <dir>
```

Read the upper voice (track 0) across bars 5-6, 11-12, 17-18, 29-30 and 35-36 of G/1005, and bars 5-6 of Am/1003.

## Fix sketch (not decided)

1. Measure Bach first: at an entry the lower voice leads, how far does the continuing upper voice move into its
   first countersubject note, and does it ever open under the lead? No table exists for it.
2. Seat the countersubject against BOTH its constraints -- the lead (order, and the certified interval) and its own
   arrival -- in the planner, never by a downstream transpose (D008).
3. Byte-identity over every entry whose seat already keeps order and arrives within the measured bound; an ear A/B on
   rich pieces for the rest.

## Why its own session

A different planner, its own anchor grid and ranking, a prior ruling (#0318) to revisit, and every lower-voice-led
entry of every imitative piece moves.

## 2026-09-21: Bach measured, half the premise refuted, and the ROOT moved one layer out

Worked by the #0467 drain session. The fix was BUILT, measured, taken to Bob, **REFUSED, and reverted**;
the finding stays OPEN with a sharper root. Nothing of this is in the tree.

### 1. The Bach table this finding said did not exist (its own fix-sketch step 1)

`corpus/canonical.db`, the 15 two-part inventions BWV 772-786, two actuators each. Entries are `tTheme`
head-restatement rows (roles head/subject/answer) on the LOWER actuator -- the one whose median pitch is
lower, since `tActuator.ordinal` is MIDI order and not register -- with that voice's own exposition entry
excluded. **296 development entries the lower voice leads:**

- the continuing UPPER voice's move into its first note of the entry: **median 2 semitones, p90 7**, max 24;
- **an octave or more: 3/296**; a twelfth or more: **1/296**;
- **it opens BELOW the lead's first note: 0/296.**

A SPINE (the continuing voice STEPS into the entry) with one short partner (an octave, 3/296), not a band.

### 2. Re-measured on master, and half of this finding's evidence is GONE

Its own 17-piece batch recomposed (duetto G 1000-1008 less 1004, invention C 1000-1004, invention Am
1000-1003), its own instrument (`scan_lower_led_entries.py`, whose trace regex needed the `cause=` suffix
added). **87 lower-led development entries:**

- **opens below the lead: 0/87** -- the inversion half of this finding is REFUTED. It was 3/105 when filed;
  #0408, the SG register work (`fd28ee68`) and #0464/#0463/#0468 have landed since.
- falls an octave or more: **8/87** (was 12/105), median |move| **3** (Bach 2), p90 **9** (Bach 7), max 19.
- **duetto G/1005, the piece Bob's sentence came from, is down to ONE plunge** (bar 23, a mirror stretto,
  -19). Its other six lower-led entries move 0, 0, -5, +2, +7, 0.

So the live residue is the PLUNGE alone, at 9.2% against Bach's 1.0% -- real, and nine times his rate.

### 3. What was built, and the measurement that killed it

`entry_planner_seam.seam_plunge_count` -- 1 when the CS voice leaps >= an octave out of what it was already
playing into its first note of the entry, a threshold count at Bach's partner and not a distance (ranking the
distance would push the seam toward a repeated note, which is not his spine) -- ranked into
`_search_anchor_grid`'s key as `(errors, inverted, warnings, PLUNGE, crossing, muddy, reused)`: below
`warning_count`, because unlike the 0%-rate role inversion this is something Bach does; above `reused`,
because it is a quality term.

It worked, as far as it can see: batch plunges **8/87 -> 4/87**, p90 **9 -> 7** (Bach's own p90), max 19 -> 16,
5 of 17 pieces changed and 12 byte-identical. Census over 90 pieces: 14 move, controls byte-identical,
error-clean 67 -> 67, total errors **28 -> 27** (an `literal_repeat` error removed from invention F/1000),
total warnings 486 -> 487 (two pieces gained a `chord_not_stated` at a bar their notes moved, one lost one).

**Bob, blind, on the error-clean result for duetto G/1005 -- the piece this finding is built on -- NAMES THE
TARGET FAULT AND REFUSES:**

> *"The entry seams (bars 3, 23, 42, 46). The engine relocates a voice to make room for an entry by leaping
> it there, rather than leading it there over the preceding two beats. A seventeen-semitone drop at bar 3 is
> a register reset wearing a melodic costume. Bach's continuing voice walks into position; this one is
> teleported."*

Fault-scoped, that ends the change. Reverted.

### 4. The root, one layer out from where this finding puts it

Bar 23 is the seam the term fixed (-19 -> -7). **Bars 3, 42 and 46 are seams the gate CANNOT SEE**, and that
is the whole diagnosis:

`entry_planner_seam._adjacent_context_notes` supplies the gate exactly three things -- a cadence ending at
the entry's start, a cadence starting at its end, and an already-planned development/peroration ENTRY ending
at its start. Exposition entries are excluded by design (the exordium recipe realises them), and **episodes
are not there at all: they are planned into the gaps AFTER the entries are seated** (the comment in
`_search_anchor_grid` says so itself -- "episode-planned-later, so grid-invisible"). In duetto G/1005's span
layout every development entry but one is preceded by an episode or by the exposition: **1 of 13 entries has
an arrival the gate can read.**

So this finding's own fix-sketch step 2 -- *seat the countersubject against its own arrival* -- **cannot be
executed where it is aimed**: at entry-seating time the arrival does not exist yet for twelve entries in
thirteen. Pricing it in the anchor grid buys only the one seam in thirteen and Bob still hears the other
twelve. That is why the term improved every number and changed nothing he could hear.

### 5. What the next session must decide (and where it lives)

Bob's sentence is the spec: *the continuing voice WALKS into position over the preceding two beats*. Three
candidate homes, and the choice is the session's real work:

1. **The episode lands the voice.** The episode is planned after the entries and already carries per-voice
   bands (`L2 Episode ... band v0=(62,74) v1=(48,58)`); make its last beats ARRIVE on the entry's opening
   pitch. The entry seat stands, the approach is planned, nothing is transposed afterwards (D008). This is
   the design that fits the pipeline's existing order -- and it is `src/episode/`, not this finding's scope.
2. **Reorder the planner** so the approach exists before the seat. Circular as it stands: episodes are
   planned INTO the gaps the entries leave.
3. **A predicted arrival** handed to the anchor grid. Cheapest, but it prices a guess.

The exposition -> bar-3 seam (Bob's worst, -17) is a fourth case again: that approach is the exordium's.

**NOT to be re-proposed** (measured, this session): ranking the seam DISTANCE rather than a threshold (it
drives the seam to a repeated note, against Bach's median of 2); and any claim that the inversion opens below
its lead (0/296 in Bach, 0/87 in ours -- that half is refuted and must not be re-raised).
