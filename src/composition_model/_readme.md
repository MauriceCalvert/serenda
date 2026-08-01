# composition_model

The **Form axis** — one class per way of building a whole piece. A composition model is the
grammar that decides a piece's shape; adding a Form means a subclass here, a registry entry
and a YAML, never a branch in the pipeline.

- `base.py` — the strategy interface every model implements.

**The models**

- `periodic.py` — the dances: binary form over a metric gait. `periodic_development.py` marks
  its Fortspinnung development span; `periodic_arioso.py` draws the cantabile arioso surface.
- `figuration.py` — the prelude: a figure over a bass.
- `prelude_arch.py` — the WTC prelude's phase-bank grammar (HEAD → SPIN → GATHER → PEDAL →
  cadence).
- `prelude_derivation.py` — the derivation prelude: whole-piece-aware planning over a growing
  material pool.
- `fortspinnung*.py` — the circle-of-fifths spun-cell Form: the model, its modulating grid,
  span/journey coverage, the plan bridge, the deterministic seatable-subject draw, and the
  event → note adapter.
- `imitative.py` — subject stated, answered, developed.
- `canon_model.py` — the strict canon: the ONE Form whose second voice is not composed but
  DERIVED from the first at a fixed distance and interval (finding #0136). It subclasses the
  imitative model for its MATERIAL (the generated subject) and replaces its TREATMENT; the
  derivation, its feasibility gate and its falsifiable invariant live in the `canon/` package.
- `variation.py` — the chaconne: a ground with variations.
- `sectional.py` — block contrast and return.
- `dialogue_model.py` — the carrier-swap dialogue, driving the line-engine socket.
- `device_schedule_model.py` — the device-schedule Form, executed by the three-ISA VM. It owns
  the pipeline SEAMS and delegates the rest: `device_schedule_geometry.py` the walk / tiling /
  key-journey re-derivation every seam shares, `device_schedule_texture.py` the
  harmonic-necessity texture choice, `device_schedule_seat.py` its seatable spun-cell selection,
  `device_schedule_vm_route.py` its routing seam into the recipe-driven realizer, and
  `device_schedule_tree.py` the run's single indented `.trace` explanation.

## Outputs

A `FormalPlan` for the piece and, through its renderers, the composed notes. Model choice is
the `composition_model` field of a genre; all randomness lives in planning, so the executor
stays deterministic.
