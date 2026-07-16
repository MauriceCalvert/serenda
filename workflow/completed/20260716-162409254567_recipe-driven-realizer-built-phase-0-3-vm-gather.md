## 2026-07-16 (16:24) — Recipe-driven realizer built (Phase 0-3) + VM gather rendered

Built the mined-grammar figuration realizer (docs/Tier3_Design/recipe_driven_realizer.md)
on s/fortspinnung-compare. NEW package src/realizer/ (23 modules): the note surface of a
figuration span is now a deterministic function of the mined verb grammar, not a hand-tuned
budget computer.

PHASE 0 (inert carrier): hoisted the 4 inverse-contract constants (PIECE_LEAP_MIN_SEMITONES,
VERB_RUN_MIN_NOTES, FRAME_DENOM_MAX, FIGURATION_DENOM_MIN) to common/constants_piece.py so the
analyser (verb_run.py imports them) and realizer bind to ONE inverse contract without cross-import
(A009) or duplication (L017). Committed the mined verb_recipes.yaml overlay to the live grammar
tree (data/grammars/device_schedule/, numbers byte-identical to mine_verb_recipes --workset
wtc_prelude). realize_dist (largest-deficit spread, reproduces mined proportions finite-exact),
realize_recipe / realize_recipe_load (base+mined merge, realize-agreement assert, param-less
fallback), realize_plan (SpanRecipe/ResolvedPlan keyed by FigurationSpec.start_bar).

PHASE 1 (VM dark on the pedal-gather): realize_context (Locus.stream_index selector, per-field
salts, bar-stable vs per-run ordinals), realize_resolve (condition_currency: clamps the mined 1/32
onto the 1/16 floor, merges, sum stays 100), realize_ladder (monotonic triad-tiled chord-tone
sweep, osc-clean by construction), realize_broken_chord/scale/hold, realize_contract
(assert_run_realizes = the exact inverse of verb_shapes.classify), realize_pack (bar budget),
realize_companion (drone), realize_emit / realize_seam / realize_span. Rerouted
device_schedule_model.render_body: brief.realizer=="vm" builds the ResolvedPlan and routes the
D.pedal gather through realize_span; body spins + close stay legacy. Added brief.realizer /
base_subdivision + --realizer CLI.

PHASE 2: realize_osc_axis (diatonic bariolage) + its contract branch. PHASE 3: the per-bar
mixed-verb accumulator (realize_span loops sr.verb_bars) + per-genre flip (the realizer knob).
DEFERRED per the design's own D014 escalations: full _trade/bass_verb multi-span dialogue (S7.6,
specced not built, prelude_fortspinnung schedules neither), the narrow chromatic oscillate
subfamily realize_neighbour (S7.3, dark on preludes), and the full DB-ingest detect_eval harness
(S10.1-10.3) -- its core claim is proven instead by a UNIT round-trip: the realizer's output fed
to the REAL verb_shapes.classify comes back V.arpeggio (and osc_axis -> V.osc_axis).

TESTS: 25 realizer tests pass (dist golden, condition_currency clamp, contract reject fixtures
E007, recipe-load merge, unit round-trip). 37 regression tests on touched shared code pass
(device_schedule_model, recipes, verb_shapes, verb_gates). No regression: seed-1000 legacy render
unchanged.

RENDER: prelude_fortspinnung C seed 1000 with realizer=vm composes 22 bars / 377 notes / 0 error
/ 0 warning, deterministic (byte-identical across two renders). The VM drives the b18-20 dominant-
pedal gather: 3-4-note ascending triad arpeggios (B-D-F, E-G-B, A-C-E) over the held G pedal,
bars fully filled, upper voice 29->39 notes vs legacy. Delivered as prelude_fortspinnung_C_1001
(.flac harpsichord + .mid + .note + .trace) to d:\downloads for the operator's audition. Bob's
read: technically clean (no hard faults, clean seam-in, correct pedal texture) but taste-noted --
the 846-style repetition reads as a study, the middle bar's E-G-B is consonant over G so tension
dips, eighths at bar-ends decelerate into the cadence. Awaiting operator ear + commit approval.
