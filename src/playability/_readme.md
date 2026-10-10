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
  span the caller states -- the kept S0 census tools pass R8's ruled 12, read off `keyboard_3`'s body by
  `ruled_hand_span` (its one home since KB3.0); the instrument file's own span stays the
  general one, prelude_voices.md S9 R8; anything but a keyboard, two or more actuators each a `span` hand, is
  refused by name, the harp's lone `span` actuator among them), `body_can_hold` (can one player's actuators
  hold a vertical) and `voice_compasses` (the consort voices' compasses the canon's seat test reads). The
  former vertical veto, its body reach loader and the narrowest-compass reader had no production caller and
  were deleted at K1; `body_reach` is the reach machinery of the S2 `playability_inner_seat.py`, deleted at
  K8 with its "inner seat" framing (nvoice_parts.md S9.1 S46). (The harpsichord file's own span is 12 since the
  operator's ruling of 2026-10-09, G3d: it now equals R8's.)
- `playability_hand_reach.py` — HAND REACH of a hand-spanned body (`keyboard_3`, `keyboard_4_hands`): every moment
  its two hands cannot hold at the stated span (`reach_faults`), read by the woven veto, the close's seat rank and
  the checker's `hand_reach` WARNING.
- `playability_part_reach.py` — PER-PART reach (G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S5.3): on a
  keyboard body stating no `hand_span` (`keyboard_2`) each part rides ONE hand (the actuator whose compass is the
  part's), and every co-onset group it strikes must fit that hand (`ActuatorReach.can_hold`: count, span, range); a
  single key always fits. `part_reaches(scoring)` and `part_reach_faults(notes, parts)`; the checker files the
  hits as `hand_reach` (`checker.piece_checker_hand_reach`, `parts=`). Reports the duetto's Device D tenth.
- `breath.py` — breath enforcement: open a rest when a wind line would overrun its breath.

## Outputs

Vetoes and rest insertions applied to the composed line, plus the compass bounds the consort
imposes. Infeasibility is fixed at source, in planning — never patched afterwards.
