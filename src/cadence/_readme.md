# cadence

**Cadence policy and cadence rendering** — deciding which close a piece gets, and stamping it
into notes. Policy is data: the templates live in `data/cadences/templates.yaml`, not in code.

**Policy**

- `cadence_policy.py` — the canonical policy facade.
- `cadence_policy_model.py` — the policy data model; `cadence_policy_load.py` its defensive
  loader and validation; `cadence_policy_select.py` the actual decisions.

**Rendering**

- `cadence_template.py` — the template model and loader.
- `cadence_renderer.py` — formulaic cadence stamps from those templates.
- `cadence_render_pipeline.py` — `render_cadence` and its private stage helpers.
- `cadence_voice_geometry.py` — the pure positional and pitch internals of the renderer.

## Outputs

A selected cadence type and its rendered notes at the planned arrival. Standing operator
rulings apply: no interior cadences — only the final close — and that close may be any
audible cadence type, decorations included, not only a perfect authentic one.
