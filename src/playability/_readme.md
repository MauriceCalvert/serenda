# playability

The **physical-instrument gate** — can the assigned player actually play this? Conditioned on
the instrumentation, so the same notes pass on one consort and fail on another. Schemas are
data and validated on load.

- `playability.py` — the instrumentation-conditioned seam.
- `playability_reach_model.py` — the actuator / instrument reach data model.
- `playability_schema_loader.py` — schema validation and loading: the falsifiable edge.
  `load_instrument_data` is the one way an instrument YAML is read, so every consumer sees a
  validated file.
- `playability_schema_fields.py` — the closed key set of each level of an instrument file (#0380)
  and the optional-field checks (`gm_program`, the tessitura band, breath).
- `playability_string_geometry.py` — bowed and plucked string-set reach geometry.
- `playability_natural_brass.py` — the harmonic-series lock: a valveless trumpet or horn only
  has the notes it has.
- `playability_vertical_veto.py` — the vertical veto and the consort-compass consumers.
- `playability_inner_seat.py` — the INNER SEAT's reach: a keyboard's own reach with every hand at R8's ruled
  span (`common.constants_texture.R8_HAND_SPAN`, 12), which a texture preset declaring `inner_seat` plans and
  renders at; the instrument file's own span stays the general one (prelude_voices.md S9 R8). Anything but a
  keyboard (two or more actuators, each a `span` hand) is refused by name, the harp's lone `span` actuator among
  them.
- `breath.py` — breath enforcement: open a rest when a wind line would overrun its breath.

## Outputs

Vetoes and rest insertions applied to the composed line, plus the compass bounds the consort
imposes. Infeasibility is fixed at source, in planning — never patched afterwards.
