# playability

The **physical-instrument gate** — can the assigned player actually play this? Conditioned on
the instrumentation, so the same notes pass on one consort and fail on another. Schemas are
data and validated on load.

- `playability.py` — the instrumentation-conditioned seam.
- `playability_reach_model.py` — the actuator / instrument reach data model.
- `playability_schema_loader.py` — schema validation and loading: the falsifiable edge.
- `playability_leap_veto.py` — the per-actuator leap veto: what a hand or embouchure cannot
  jump.
- `playability_string_geometry.py` — bowed and plucked string-set reach geometry.
- `playability_natural_brass.py` — the harmonic-series lock: a valveless trumpet or horn only
  has the notes it has.
- `playability_vertical_veto.py` — the vertical veto and the consort-compass consumers.
- `breath.py` — breath enforcement: open a rest when a wind line would overrun its breath.

## Outputs

Vetoes and rest insertions applied to the composed line, plus the compass bounds the consort
imposes. Infeasibility is fixed at source, in planning — never patched afterwards.
