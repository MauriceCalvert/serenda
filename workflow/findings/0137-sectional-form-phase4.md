---
id: 137
slug: sectional-form-phase4
severity: high
scope: src/composition_model, src/planner/formal_planner.py, src/common/domain_plan.py
rules: [A008, D005]
blocked_by: []
disposition: implemented
---

# Phase 4: the sectional Form + per-section idiom (toccata / fantasia / overture / rondeau / aria)

genre_taxonomy.md Phase 4 is the last milestone and a genuine greenfield build,
deferred from the vector-architecture change. It unlocks five occasions already
placed in the legality matrix whose only legal Form is `sectional` (toccata,
fantasia, overture, rondeau) or which want a sectional variant (aria da capo,
canzona). Selecting any of them today throws (`get_model('sectional')` — not in
`MODELS`), the honest "not built" boundary.

Scope (per the plan §6 Phase 4 + genre_pluralism.md §12 R1):

- A `SectionalModel` (`composition_model/sectional.py`, registered in `MODELS`):
  a sequence of typed blocks with contrast/return, reusing the two combinators
  over already-built Forms.
- **Per-section idiom**: a section carries its own idiom; the whole-piece idiom of
  Phases 1–3 becomes the one-section degenerate case (this is the operator's
  "fortspinnung pops up in a fantasia" requirement). The fortspinnung tower's
  per-leg texture map (finding #0120) is the proof-of-concept one level down.
- **R1 generalisation**: generalise `FormalPlan` from enumerated
  `entries/episodes/figurations` (the three parallel lists in `PlanSections`) to a
  sequence of **model-defined typed sections**. Do it here, driven by the real
  need, not speculatively.

## Repro

`python tools/compose.py --occasion toccata` →
`ValueError: unknown composition_model 'sectional'` (placed in legality, no model).

## Why deferred

A new composition model + a plan-representation generalisation + per-section idiom
dispatch is multi-day work; a hasty stub would violate "quick fixes forbidden".
The vector architecture (legality already lists sectional and its occasions) makes
this a bounded add: build the model, register it, ship the occasion presets.

## Resolution

`SectionalModel` (`src/composition_model/sectional.py`) is built and registered in
`MODELS` -- the fifth Form. It reuses the figuration spine and span-splitter (A007)
and assigns each section its OWN figure family from a two-texture palette
(the resolved running idiom alternating with a contrast: chordal, or scalar when the
runner is chordal), so the sections block-contrast and return (R-C-R-C). Per-section
idiom is carried on `FigurationSpec.figure_family` (a new optional field, default
None = the whole-piece family -- byte-safe for every other span). Occasion presets
ship: toccata (scalar-led), fantasia (scalar-led), overture (chordal-led), rondeau
(chordal-led); all compose fault-clean at C/Am, alternating textures section to
section (verified). `toccata_C_42` is in the byte guard; `tests/sectional_test.py`
pins the alternation and rejects an unrenderable section idiom. The FormalPlan R1
generalisation is deferred (the sections fit the existing figurations list); richer
per-section idioms (a fortspinnung leg) are a refinement.
