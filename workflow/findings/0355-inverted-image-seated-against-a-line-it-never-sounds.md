---
id: 355
slug: inverted-image-seated-against-a-line-it-never-sounds
severity: high
disposition: implemented
scope: canon.seat
rules: [D010, L017]
blocked_by: []
---

## Problem

The canon seats an image voice with `weave_place.seat_octave_for`, which knows a diatonic **level**
and not a **map**. For an INVERTED map the pitches it measures are not the pitches
`canon_image.images` then mints: the probe realises `base + level + pl`
(`weave_place.realized_midis`), the mint realises `base + image_position(m, pl)` =
`base + level + (2*(axis-1) - pl)` (`canon_image.images`). The two differ by `2*(axis-1) - 2*pl` --
the mirror the seat search does not know about.

So the seat octave is chosen to put a pitch set the piece never sounds nearest the planned centre.
Every preset with `inversion: true` is affected: `contrary`, `contrary_accompanied`, `fifth_inverted`,
`fifth_accompanied`.

## Repro

```python
line = WeaveLine((1, 2, 3, 4, 5, 4, 3, 5), (Fraction(1, 8),) * 8, (0, 1, 2, 3, 4, 3, 2, 4), "S")
m = TransportMap(delay=0, scale=1, reverse=False, level=4, inversion=True, axis=1, mode="tonal")
seat_octave_for(line=line, key="C", level=m.level, band=(29, 89), centre=75)   # -> 4
[p.pitch for p in images(line=line, key="C", seat_octave=4, m=m, voice=0, span=line.total,
                         role="S", body_end=None)]
# -> [67, 65, 64, 62, 60, 62, 64, 60], median 64
```

The seat was asked for a median near **75** and the image sounds a median of **64** -- eleven
semitones below the plan. At octave 5 it would sound 76, one semitone off. The probe's own reading at
octave 4 is 72 and at octave 5 is 84, so it picks 4 and is wrong by an octave.

## Root

One function is asked a question about an image while being handed only half of what defines it. This
is D010's shape read backwards: the seat is CONSTRUCTED against one line and the gate then checks
another. `weave_place` is the weaver's primitive and correctly knows nothing about `TransportMap`;
the canon is the caller that owns the map, and it is the canon's business to probe the line it will
actually mint (L017: one pitch model, `canon_image._midi`, for both).

## Why it surfaced now, and what it does NOT change

Pre-existing: `canon_admit.admits` and `canon_engine.build_ctx` passed `level=v.map.level` before
#0354 exactly as they do after it. What #0354 removed was the accident that hid it. Under the old
authored 18-semitone keyboard bands the mis-seated mirror usually fell OUTSIDE the band, raising a
`range` fault (`PAIR_GATE_HARD_KINDS`), so the draw simply refused the subject and redrew --
`canon_fifth_accompanied` seated only **2 of 20** drawn subjects. With the gate compass now the
instrument's own `(29, 89)`, nothing catches it: the piece composes 0-error with its follower seated
at an arbitrary octave relative to its planned centre.

Measured on the composed `canon_fifth_accompanied` C/1000: voice 0 sounds 59-79 against a planned
centre of 75.

## Fix (not applied -- it is a reseat, and reseats are ear-gated)

Probe the IMAGE. A canon-local seat that realises `canon_image`'s own pitches per candidate octave
and takes the in-band octave whose median is nearest the centre, replacing `weave_place.seatable` /
`seat_octave_for` at `canon_admit.refusal` and `canon_engine.build_ctx` only. `weave_place` is
untouched (the weaver and the episodes seat by level and are right to).

## Why it is not folded into #0354

It moves **six** genres, not the three #0354 names: the three inverted presets on distinct-body
consorts (`canon_contrary`, `canon_fifth`, `canon_contrary_accompanied`) reseat too, and all three
are already operator-ear-approved. #0354's own *What must NOT be done* forbids a silent reseat, and
bundling two reseats would make its A/B unreadable -- neither ear verdict would name a cause. This
needs its own confirming compose and its own ear gate.

## Consequence while open

`canon_fifth_accompanied` and `canon_contrary_accompanied` are auditioned with their follower's
register chosen by an accident rather than by the register plan. The canon is still strict (the
derivation invariant re-mints through `canon_image` and agrees); only the OCTAVE the image is seated
at is wrong.

## Resolution

Implemented 2026-09-14 on `s/canon-image-seat`. The finding's root reproduced EXACTLY -- probe
`base + level + pl` against mint `base + level + (2*(axis - 1) - pl)`, the fixture's seat asked for
a median near 75 and sounding 64 -- which is why the fix is the one it proposed, unaltered.

- `canon_image.image_midis` returns the pitches the image SOUNDS at a candidate octave, sharing
  `_midi` with `images`. Probe and mint verified identical at every octave, so the class of
  disagreement is now unrepresentable rather than merely repaired (L017).
- `canon/canon_image_seat.py` (new, 16 statements) runs the same octave search over that reading.
- `canon_admit` (x2) and `canon_engine` (x1) call it. `weave_place` is untouched: the weaver and
  the episodes seat by level and are right to.

**Verified.** Non-inverting genres byte-identical (`canon`, `canon_third`,
`canon_third_accompanied`). Of 16 pieces (4 inverting presets x 4 seeds) 10 reseat; all 16 are
error-clean; warnings fall 83 -> 62. 479 canon tests pass. Lawcheck clean.

## Ear gate: it is RIGHT and it is NOT ENOUGH

Operator, 2026-09-14, on the A/B: *"B are better seated, more breathing room between voices. A are
more pleasing to the ear."* Both halves are true and measurable, and the reason is a SECOND defect
this one uncovered.

`_keyboard_centres` builds the register plan RELATIONALLY -- `anchor + real_semitones(offset -
top)`, one anchor with every other image transported from it by its own map. The seat search is
per-voice and INDEPENDENT: it minimises `|median - centre|` for each image alone, and nothing
anywhere enforces the spacing those centres encode.

| preset (C/1000) | planned gap | master | this fix |
|---|---|---|---|
| `canon_fifth_accompanied` | 7 | **9** | 19 |
| `canon_fifth` | 20 | **19** | 31 |
| `canon_contrary_accompanied` | 11 | 9 | 9 (unmoved) |

Both voices used to sit ~6-8 semitones BELOW their centres -- wrong absolutely, right relatively.
The corrected seat wins 2 semitones of absolute error on one voice (6 -> 4) and pays 10 semitones
of spacing, because the octave candidates are a near-tie and the tie-break is worth an octave. So
the old bug was accidentally reproducing the plan's relative structure, which is what the ear
heard.

**This fix must not be auditioned alone.** It is correct -- seating against notes the piece never
sounds is indefensible in any reading -- but the register it produces is worse to the ear until
the seat honours the plan's GAPS rather than each voice's nearest octave. That is the completing
work, and it is being done in the same session rather than filed (the 2026-08-03 ruling: a finding
is for work deserving its own session, not for the debris of the one you are in).

Committed on the operator's explicit instruction with that known incompleteness, so the two land
as separate reviewable commits rather than one unreadable diff.

## Residual

`canon_contrary_accompanied` C/1001 goes 1 -> 3 warnings: the reseat moves voice 2 where it makes
parallel fifths with the bass at bar 6 beat 2 (A4/D3 -> G4/C3). Seating and parallel-avoidance are
not jointly decided -- the solver placed around the old octave -- so moving a voice can break an
accommodation it had already made. Warnings, never a gate; net across the 16 is 83 -> 62.
