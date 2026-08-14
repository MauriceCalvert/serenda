---
id: 0298
slug: preludes-crash-at-bars-60-on-a-far-point-compass-overflow
severity: medium
disposition: implemented
scope: src/realizer/realize_span.py, src/realizer/realize_broken_chord.py
rules: [L003]
blocked_by: []
---

# `prelude` crashes at `--bars 60` on a born-in-compass overflow: the diminished far-point cell overshoots the right-hand ceiling

Surfaced 2026-08-14 during the #0207 Phase-2 sweep (unrelated to that work — it reproduces on
plain baseline `master`). A long prelude places a wide/diminished figure cell at the tonal far
point; the cell's top overshoots the harpsichord right-hand planning ceiling (MIDI ~89/C6, seen
reaching 91), and the born-in-compass assert (L003, R014 Tier 1) fires — a hard crash, not a
degraded surface. This is the **#0018 register-ceiling family**: the far-point cell is already
seated near the ceiling and has no headroom (the same structural fact #0207's register octave-event
attempt hit from the other side).

## Repro

```
python tools/compose.py --genre prelude --home-key C  --seed 1003 --bars 60 --mechanical --no-pdf
python tools/compose.py --genre prelude --home-key Am --seed 1004 --bars 60 --mechanical --no-pdf
python tools/compose.py --genre prelude --home-key Em --seed 1006 --bars 60 --mechanical --no-pdf
python tools/compose.py --genre prelude --home-key Bm --seed 1003 --bars 60 --mechanical --no-pdf
python tools/compose.py --genre prelude --home-key F  --seed 1006 --bars 60 --mechanical --no-pdf
python tools/compose.py --genre prelude --home-key Dm --seed 1006 --bars 60 --mechanical --no-pdf
```

**6 of 64** preludes crash across an 8-key × 8-seed b60 sweep. The crash is in the spun realiser's
born-in-compass guard (`spun_parallel` / the seat) when the far-point diminished cell is transposed
up into the far key and its top exceeds the right-hand compass.

## Why it is its own finding

It is not a #0207 defect — #0207 is that the arc is inaudible; this is a hard crash at a length
Bach preludes routinely reach. It has a concrete 6-case repro and a clear family lineage (#0018).
It deserves its own session: the fix is a root-cause register/cell question (a cell whose reach
cannot be seated in compass at the far point must be drawn NARROWER or re-octaved at source, never
clamped — capping is illegal), which is the same structural wall #0207's register carrier hit and
overlaps the "narrow the far-point climax cell" design direction.

## Fix direction (do not clamp)

The generator must not produce a cell it cannot seat in compass. Either the figure draw at the far
point selects a narrower cell when the seated top would breach the ceiling, or the register plan
re-octaves the whole cell down at source. The born-in-compass assert is correct to fire; the defect
is upstream, in the draw/seat that hands it an unseatable cell.

## Provenance

Recorded 2026-08-14 from the #0207 dissonance-carrier b60 sweep; confirmed to reproduce identically
on baseline `master` (both before/after the reverted experiment), so it is pre-existing and not that
work's. Filed on operator instruction.

## Resolution 2026-08-14 -- the crash is the PEDAL ARPEGGIO, not the diminished far-point cell

The original diagnosis above was WRONG about the culprit, and instrumenting the born-in-compass
assert settled it: on every crashing piece (my regression on `prelude Bm 1001` and all six baseline
repros) the overflowing span is a **`family=pedal`** span with `cell=None` -- the dominant-pedal
GATHER's arpeggio, NOT the spun diminished cell at the far point. The far-point cell was a red
herring; the crash sits in the closing gather, which a long b60 prelude reaches and a short one does
not (hence "only at --bars 60").

**Exact root cause (measured, not argued).** The pedal figure seat reserves a fixed
`_MAX_OFFSET = 12` diatonic steps of headroom (`realize_span`), and `voice_base_pos` then seats the
arpeggio so its top sits at or below the right-hand ceiling under THAT reservation. But the
`broken_chord` cascade -- and the `cadence_arch` funnel, which deliberately climbs to the summit
every gather-close -- reaches rung `span_rungs - 1`, and `span_rungs = _ARPEGGIO_SPAN_OCTAVES(2) *
rungs_per_octave(slot)`. `rungs_per_octave` is **3 on a seventh** (D4), so the dominant-pedal V7's
cascade tops out at rung 5 = diatonic offset **13**, one MORE than the reserved 12. The summit
therefore sat one diatonic step above the ceiling and the L003 assert fired. Confirmed at the note
level: `top_diatonic_midi` 90/91 against a ceiling of 89, no chromatic snap involved -- a pure
off-by-one in the reservation. (A triad tiles the octave in 2 rungs, summit offset 11 <= 12, so
triad pedals never overflowed and no short prelude crashed.)

**Fix (at source, no clamp).** `realize_broken_chord.arpeggio_summit_offset(slot)` computes the true
top-rung offset from the live ladder, and `realize_span._realize_bar` reserves THAT per bar instead
of the fixed 12. The seat then re-octaves the arpeggio DOWN where the seventh cascade needs the room
(L003/L025/D008: born in compass, never folded). Measured byte-identical on every non-crashing piece
(the register target keeps the seat stable; the reservation only bites at the ceiling), so it is a
pure crash-fix, not a register change. All six baseline repros above plus the full 8-key x 8-seed b60
sweep (64/64) now compose with zero crashes.

Falsifiable fixtures: `tests/arpeggio_summit_offset_test.py` (the seventh ladder reserves 13 > the
retired 12; the triad reserves its own 11; the reservation equals the actual top-rung offset for
every ladder).
