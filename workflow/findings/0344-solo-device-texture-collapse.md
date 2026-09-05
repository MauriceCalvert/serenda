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

2. **The rhythmic collapse is a HARMONIC-GRID slot-granularity difference, not a cell difference --
   PINNED.** The upper voice in the solo bars realises the SAME 3-note cell `(5, -2)` as the body,
   but ONCE per bar (3 notes @ 0.25) where the body spins it TWICE per bar (6 notes @ 0.125). The
   `.trace` `realise` lines settle it: every non-solo device realises v0 at **6/bar** (D.imitate
   b16-19 = 24 v0 / 4 bars; D.sequence b21-22 = 12 v0 / 2 bars; D.trade b4-5 = 12 v0 / 2 bars),
   while **D.solo b23-24 = 6 v0 / 2 bars = 3/bar** -- with the identical cell, develop=state, and one
   root/bar (`build_spans` hands every device `body_roots[spent:spent + bars]`, ~L288). The spin
   policy realises ONE figure per HARMONIC SLOT, so the halving is the grid's slot granularity: the
   body bars carry HALF-BAR slots (two chords/bar -> two figures -> 6 notes @ 0.125), the
   solo/pre-close bars carry FULL-BAR slots (one chord/bar -> one figure -> 3 notes @ 0.25). This is
   the harmonic rhythm BROADENING as the piece approaches the cadence -- itself idiomatic -- but the
   spin cell stretches to crotchets under it, and the by-design bass-drop then leaves the bare slow
   line the ear rejects. (Grid granularity, note beat positions: body b18 places figures every
   half-beat @ 1.00/1.50/2.00/2.50/3.00/3.50; solo b23 every beat @ 1.00/2.00/3.00.)

So the out-of-place feel is NOT the unaccompaniment (Bach's solo passages ARE unaccompanied) -- it
is that the solo inherits the pre-cadence harmonic-rhythm broadening AND loses its accompaniment at
the same time, so a running prelude suddenly plays a bare, slow, one-line fragment. A moto-perpetuo
solo should keep the running figuration RATE, alone.

## Impact

A CLASS, not a one-off (operator's whole-24 verdict: "out-of-place passages are COMMON"). Every
seed whose device schedule draws `D.solo` in a running-figuration genre gets a texture the operator
ruled musically wrong. Checker-clean (0 errors) -- an ear defect the checker cannot see, so it never
gated. Distinct from the parked CLOSE/CADENCE arc: the actual cadence (b25-26) is fine; the solo is
a BODY-side figuration/device defect.

## Fix sketch (ear-gated -- operator's taste is the gate)

The mechanism is pinned (above): the solo bars fall in the pre-cadence harmonic-rhythm broadening
(full-bar slots), so the spin cell realises at 3/bar, and the bass-drop compounds it. Candidate
directions, in rough order of scope -- the CHOICE is the operator's ear:

- **(A) Keep the solo's figure RATE at body density.** Subdivide the solo span's figuration so the
  single surviving line runs at the body's slots/bar regardless of the broadened harmonic rhythm
  under it (a moto-perpetuo unaccompanied line over the slower harmony -- the Bach idiom). Scope: the
  solo device's figure tiling / a per-slot subdivision on solo bars. Cleanest musically; the S13.7
  risk is that changing the solo span's realisation must NOT perturb the figure on non-solo spans.
- **(B) Do not schedule D.solo where the harmonic rhythm has broadened.** A device-schedule
  placement rule (solo only in full-density regions). Avoids the render change but forfeits a solo
  near the close where Bach often puts one.
- **(C) Accept the broadening but bar the bass-drop from making it BARE** -- e.g. keep a sparse
  companion, or only drop the bass where the surviving line still runs. Weakest (a solo that keeps
  its companion is not a solo).

Direction (A) is the one that matches the corpus; it is the recommended starting point.

**Constraint to respect:** the figure trajectory is S13.7-protected (the register campaign proves
the FIGURE byte-identical). A solo-texture change is a body-side figure change, so it must be shown
NOT to perturb the register/figure proof on non-solo spans -- change the solo span's cell/rhythm
only, leave every other span's figure untouched. Two prior body-side ending attempts died on this
same fixed-figure wall (`register_authority_specs.md` §13.11/§13.13), so scope the change to the
solo device specifically.

**Gate:** ear-gated (a texture change; operator's taste, not just Bob's correctness). Bob can
confirm the fixed solo reads as coherent moto-perpetuo; the operator's ear ratifies before merge
(memory: do not merge ear-gated texture changes without the operator).

## Update 2026-09-05 — citations re-anchored (rename hygiene moved the module)

Re-verified at `b5e79e44`. The mechanism is intact and the diagnosis stands unchanged; two paths in
the Root cause section were moved by the rename-hygiene phases that landed after this finding was
written (2026-09-02, `1e8d5a1`-era sweep), so they are repointed here rather than left to misdirect
the session that picks this up:

| cited above | actual, verified at `b5e79e44` |
|---|---|
| `device_isa.py` (the "solo is a spin whose bass is dropped" docstring) | `src/device_schedule/device_schedule_device_isa.py` |
| `device_schedule_model.render_model_body` seam 3b, ~L386 | `src/composition_model/device_schedule_model.py:369` (def), the voice-1 drop at **:388** |
| `device_schedule_geometry.solo_bars` | unchanged — `src/composition_model/device_schedule_geometry.py:185` |

The by-design bass drop is still the one line `span_notes = [n for n in span_notes if n.voice == 0]`.
Direction (A), the S13.7 figure-byte-identity constraint, and the ear gate are all unaffected.
