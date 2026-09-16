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
