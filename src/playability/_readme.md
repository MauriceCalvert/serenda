# playability

The **physical-instrument gate** — can the assigned player actually play this? Conditioned on
the instrumentation, so the same notes pass on one consort and fail on another. Schemas are
data and validated on load.

- `playability.py` — the instrumentation-conditioned seam.
- `playability_reach_model.py` — the actuator / instrument reach data model.
- `playability_schema_loader.py` — schema validation and loading: the falsifiable edge.
  `load_instrument_data` is the one way an instrument YAML is read, so every consumer sees a
  validated file; it refuses a missing `label` and a `name` that is not the file stem.
- `playability_schema_fields.py` — the closed key set of each level of an instrument file (#0380)
  and the field checks (the required `gm_program`, the tessitura band, breath).
- `playability_string_geometry.py` — bowed and plucked string-set reach geometry.
- `playability_natural_brass.py` — the harmonic-series lock: a valveless trumpet or horn only
  has the notes it has.
- `playability_body_reach.py` — a body's reach: `body_reach` (a keyboard's own reach with every hand at a
  span the caller states -- the kept S0 census tools pass R8's ruled `common.constants_texture.R8_HAND_SPAN`,
  12, until KB3 moves it into the keyboard formation's `hand_span`; the instrument file's own span stays the
  general one, prelude_voices.md S9 R8; anything but a keyboard, two or more actuators each a `span` hand, is
  refused by name, the harp's lone `span` actuator among them), `body_can_hold` (can one player's actuators
  hold a vertical) and `voice_compasses` (the consort voices' compasses the canon's seat test reads). The
  former vertical veto, its body reach loader and the narrowest-compass reader had no production caller and
  were deleted at K1; `body_reach` is the reach machinery of the S2 `playability_inner_seat.py`, deleted at
  K8 with its "inner seat" framing (nvoice_parts.md S9.1 S46).
- `breath.py` — breath enforcement: open a rest when a wind line would overrun its breath.

## Outputs

Vetoes and rest insertions applied to the composed line, plus the compass bounds the consort
imposes. Infeasibility is fixed at source, in planning — never patched afterwards.
