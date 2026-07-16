## 2026-07-16 (15:15) — E001 design: mined-grammar figuration realizer (src/realizer)

Ultracode session, branch s/fortspinnung-compare (off master@48757b1).

Operator asked for the canonical / Rolls-Royce fix to the root blocker surfaced this
session: the legacy ~5223-SLOC budget-compute figuration engine consumes NO mined recipe.
The device_schedule VM binds verb -> figure-family NAME and DELEGATES note-making to the
legacy family renderers (verb_isa: "a verb names a figure family, it does not introduce a
new note maker"); grammar_recipes reads only `realize:`, so every mined param is dropped at
load. Pasting the mined recipes into base_recipes.yaml is a literal no-op.

Deliverable: docs/Tier3_Design/recipe_driven_realizer.md -- a full E001 design (no code) for a
new pure package src/realizer/ that makes the note surface a DETERMINISTIC function of the mined
grammar. Produced by a 19-agent ultracode workflow (6 readers -> 3 independent designs -> 3
judges -> synthesis -> 5 adversarial critiques -> finalize), then reviewed by hand against source.

Spine: pure-function-per-primitive core (A001 table); mined DISTRIBUTIONS resolve via a finite
Euclidean spread indexed by position (A005/D005/V001, no RNG, byte-reproducible); the build
contract assert_run_realizes is the literal INVERSE of the DETECT classifier (verb_shapes), so the
surface re-mines to the grammar it was told to emit (round-trip by construction). Reuse verbatim:
HarmonicGrid, spell_and_emit, find_pair_parallels, subject generator, render_spun_span, cadence
engine. 30 modules, all M008-clean; 4 inverse-contract constants hoisted to common/constants.py so
the realizer never imports analysis/ (A009).

Honest boundary (design section 2.3): on prelude_fortspinnung the mined VERB recipes reach only the
pedal-gather + close; the 16 body bars are V.subject (no verb params) and DELEGATE whole to the
existing spinner -- the body corpus character is a Phase-3 lever (the subject generator), not verb
recipes. arch reproduced at phrase granularity (a within-run arch re-DETECTs as osc_axis --
confirmed vs osc_mask). suspension + cadence-oscillate params PARKED (no v1 consumer).

Rollout: one knob realizer=legacy|vm, dark per-genre. Phase 0 inert plumbing -> Phase 1 VM on the
pedal-gather (first gate = seed-1000 smoke render: two-layer round-trip w/ harmony-agreement
pre-gate + precision floors, Bob-clean, operator ear) -> Phase 2 oscillate/hold -> Phase 3
mixed-verb/body -> Phase 4 retire rhythm_budget + emergent-contour families.

7 open questions + 8 risks logged in the doc (load-bearing: OQ-1 condition_currency is the one
knob the mine does not prescribe and the round-trip cannot validate -> ear-gated on seed 1000).

DESIGN ONLY -- no code written. Build deferred to operator go-ahead. Also delivered this session:
seed-1001 sibling fortspinnung render (A/B vs the seed-1000 reference) to d:/downloads/.
