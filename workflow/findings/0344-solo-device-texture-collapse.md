---
id: 344
slug: solo-device-texture-collapse
severity: medium
disposition: open
scope: composition_model.device_schedule
rules: []
blocked_by: []
---

## Problem

The `D.solo` device renders a texture that is "completely out of place" in a running-figuration
prelude: the bass drops (by design) AND the upper voice collapses to bare crotchets, so a
moto-perpetuo piece suddenly plays a sparse two-bar unaccompanied fragment right before the close.
This is the concrete repro of the whole-24 owed-ears verdict's out-of-place-texture CLASS
(operator, 2026-08-27; the interim `task_803900f8`): "Lower voice tacet + upper bare crotchets in a
running-16th prelude, completely out of place." Operator chose to fix it; not yet started (R0.4 of
`docs/Tier3_Design/nvoice_readiness.md`).

## Repro

`compose --genre prelude --home-key Bb --seed 22` (26 bars, 0 errors, 1 warning). Per-bar per-track
note density (`.note`, dur in beat units):

```
bar 18-22:  tk0 (upper) = 6 notes/bar @ 0.125 (running)   tk1 (lower) = 3-5 notes/bar   <- body
bar 23-24:  tk0 (upper) = 3 notes/bar @ 0.25  (crotchets)  tk1 (lower) = 0 (TACET)       <- D.solo
bar 25-26:  tk0/tk1     = 9-12 notes/bar @ 0.0625 (flourish)                             <- D.close PAC
```

The device schedule (`.trace`): `WALK -> D.trade . D.imitate . D.sequence.up . D.solo . D.close`;
`b23-24  D.solo  a single unaccompanied line (bass tacet)  |  op cell (5, -2) develop=state`.

## Root cause

Two facts combine at a solo span:

1. **The bass-drop is BY DESIGN and correct.** `device_schedule_geometry.solo_bars` marks the solo
   bars; `device_schedule_model.render_model_body` (seam 3b, ~L386) drops voice 1 for those bars
   (`span_notes = [n for n in span_notes if n.voice == 0]`) -- a solo IS one unaccompanied line. And
   the solo device is NOT a sparse policy: `device_isa` realises solo through the SAME `spin` policy
   and the SAME invariant cell as the body ("solo is a spin whose bass is dropped", device_isa.py
   docstring). So the cell is not the difference.

2. **The rhythmic collapse is the defect, and it is a harmonic-rhythm / slot-density difference,
   not a cell difference.** The upper voice in the solo bars realises the SAME 3-note cell `(5, -2)`
   as the body, but ONCE per bar (3 notes @ 0.25) where the body spins it TWICE per bar (6 notes @
   0.125). `build_spans` hands every device one root per bar (`body_roots[spent:spent + bars]`,
   device_schedule_model.py ~L288), so the doubling in the body comes from the HARMONIC GRID
   subdividing a body bar into two slots while the pre-close solo region carries one slot per bar --
   the spin policy realises one figure per slot, so half the slots means half the figures and the
   cell stretches to crotchets. Dropping the bass on top of that already-halved upper line yields
   the bare-crotchet solo the ear rejects.

   **The exact slot-density locus is the fix session's first task** -- confirm whether the
   pre-close/solo bars carry a slower harmonic grid (one slot/bar) than the body (two slots/bar) and
   why (harmonic planner vs device tiling). The observable (same cell, half the figures per bar) is
   pinned; the slot-density source is not yet.

So the out-of-place feel is NOT the unaccompaniment (Bach's solo passages ARE unaccompanied) -- it
is that the solo does not keep the piece's running figuration RATE. A moto-perpetuo solo should be
the SAME running line at the SAME density, alone; here the density halves and the notes stretch to
crotchets.

## Impact

A CLASS, not a one-off (operator's whole-24 verdict: "out-of-place passages are COMMON"). Every
seed whose device schedule draws `D.solo` in a running-figuration genre gets a texture the operator
ruled musically wrong. Checker-clean (0 errors) -- an ear defect the checker cannot see, so it never
gated. Distinct from the parked CLOSE/CADENCE arc: the actual cadence (b25-26) is fine; the solo is
a BODY-side figuration/device defect.

## Fix sketch (ear-gated -- operator's taste is the gate)

The fix direction that matches Bach: a `D.solo` span should inherit the body's running figuration
(cell + density), rendered on the single surviving voice -- an unaccompanied moto-perpetuo line, not
a slow fragment. The next step is to pin WHERE the solo span's `FigurationSpec` gets its sparse cell
(the per-device cell/rhythm assignment in the device-schedule figuration build) and make a solo
inherit the body cell/rhythm instead of drawing a sparse one.

**Constraint to respect:** the figure trajectory is S13.7-protected (the register campaign proves
the FIGURE byte-identical). A solo-texture change is a body-side figure change, so it must be shown
NOT to perturb the register/figure proof on non-solo spans -- change the solo span's cell/rhythm
only, leave every other span's figure untouched. Two prior body-side ending attempts died on this
same fixed-figure wall (`register_authority_specs.md` §13.11/§13.13), so scope the change to the
solo device specifically.

**Gate:** ear-gated (a texture change; operator's taste, not just Bob's correctness). Bob can
confirm the fixed solo reads as coherent moto-perpetuo; the operator's ear ratifies before merge
(memory: do not merge ear-gated texture changes without the operator).
