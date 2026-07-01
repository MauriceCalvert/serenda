---
id: 119
slug: i1-fortspinnung-development-periodic
severity: medium
scope: src/figuration/gait_renderer.py, src/composition_model/periodic.py, src/common/constants.py
rules: [A005, A006, A008, D005, D008]
blocked_by: []
disposition: implemented
---

# I1 — Development as a surface relation in the periodic model (Fortspinnung, in the dance's tongue)

First integration milestone of Part B (component_refactor_plan.md). The periodic
model develops its material by reusing the freed soft-cost `CounterpointSolver`
(Part A) **over the dance's own rhythm** -- NOT via the invention episode
renderer. Fortspinnung is a surface *relation* realised in each model's own
tongue (genre_pluralism.md S6): the binary spine, cadences and time-governor are
untouched; only the second-half body span's surface changes.

## Design history (why the episode renderer was dropped)

The first cut wired `render_episode` (the imitative episode engine) into
periodic. Ear-gate (operator, seeds 13/42/3331): "cute, but the syncopation
sounds Irish folk" and "the rhythm falls apart from bar 17." Diagnosis: the
episode engine's rhythm is invention-idiomatic by design -- `select_transform`
(diminish/dotted off the tension curve), the figure diminution
(`DENSITY_BY_TRANSFORM_TYPE`), and the drift-cap free tail -- which shredded the
minuet gait into 16th runs and jig figures. Operator ruling (the architecture):
Fortspinnung differs by model (dance != invention != toccata) -- same abstract
verb, different *realisation*; reuse the model-neutral **solver**, realise the
**rhythm** per model. `render_episode` is really `render_invention_episode`; a
dance's development must be rendered in the gait's rhythm.

## Design (what was built)

1. **`render_gait_development`** (`figuration/gait_renderer.py`), a sibling of
   `render_gait` reusing its rhythm engine + emit tail: the gait melody spun
   DOWN in a descending sequence (the gait walk toward per-bar anchors that fall
   a step per bar), in the GAIT rhythm (one repeated statement cell -- eighths /
   quarters, never 16th diminution). The accompanying voice is voiced by the
   soft-cost `solver.solve_voice` on the SAME gait rhythm grid, with the melody
   fixed. Key solver-contract details (learned the hard way): the melody rides a
   `FrozenNeighbour` with `reg_off = mel_open - bass_open` (an `ExistingVoiceGrid`
   forces `reg_off==0`, hiding the ~2-octave gap and letting spacing violations
   through) and `oriented_intervals=True` (an above-neighbour's parallel fifth
   otherwise reads as a fourth and slips the veto). The open/close verticals are
   pinned to chord tones imperfect below the melody (`_seam_bass_position`) so no
   parallel perfect slips into the medial/final cadence -- the solver can't see
   the abutting stamps. No fallback: an infeasible solve asserts (fix at source).
2. **`periodic._mark_development_span`** marks the latest second-half body span
   (>= 2 bars, after the midpoint) via `melody_develops`; `render_body`
   dispatches it to `render_gait_development`. Deterministic (no extra
   `content_rng` draw) -> OFF byte-identical. If no span qualifies, none is
   marked (a short dance restates -- placement, not a degraded fallback).
3. **Gate** `PERIODIC_USE_FORTSPINNUNG` (env `SERENDA_PERIODIC_FORTSPINNUNG`,
   default OFF) -> corpus byte-identical when OFF.

The development is a periodic `render_body` *mode*, not an episode -- so no
`plan.episodes`, no coverage-validator change, no harmonic-grid change; the
sections tile exactly as before (the span is re-rendered, not re-carved).

## Repro / evidence

```
# OFF (default) -- byte-identical to the golden:
python tools/compose_cli.py briefs/minuet_probe.yaml --seed 42 --out /tmp/off --mechanical
cmp /tmp/off/minuet_C_42.note tests/golden/byte_identity/minuet_C_42.note   # identical

# ON -- development in the gait rhythm, 0 hard errors:
SERENDA_PERIODIC_FORTSPINNUNG=1 python tools/compose_cli.py briefs/minuet_probe.yaml \
    --seed 13 --seed 42 --seed 3331 --seed 7 --out /tmp/on --mechanical
# 0 errors all seeds; development bars 9-14 durations in {1/8, 1/4, 1/2} --
# the 16th runs / dotted jig figures of the episode version are GONE.
```

## Resolution

Implemented on branch `s/i1-fortspinnung`, gated OFF. Verified: OFF byte-identical
(byte-identity guard green; minuet_C_42 .note == golden); imitative path
untouched (`episode_planner`/`plan_invariants` reverted to master byte-for-byte);
ON valid across seeds 13/42/3331/7 (0 hard errors, warnings in the legacy-gait
band); development rhythm is clean gait rhythm. Tests: `periodic_fortspinnung_test`
(incl. a falsifiable RaisingCounterpointSolver proving the solver is load-bearing,
and `_seam_bass_position`/`_mark_development_span` reject fixtures) +
periodic/figuration/guard green; lawcheck exit 0. **Merge blocked on the operator
ear-gate** (no automated oracle) -- A/B .mid in D:/Downloads. Follow-ons: quote
the piece's own head as the spun motif (needs the melody-core head, currently
parked); the figuration/toccata hosts (each in its own tongue); I2 (two-voice
imitation via the soft-cost solver, where the full voice-seating harness is
warranted).
