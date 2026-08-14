---
id: 0298
slug: preludes-crash-at-bars-60-on-a-far-point-compass-overflow
severity: medium
disposition: open
scope: src/realizer/spun_parallel.py, src/planner/figure_register_trajectory.py, src/composition_model/device_schedule_model.py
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
