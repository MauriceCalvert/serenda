"""Cadence renderer -- formulaic stamps from data/cadences/templates.yaml.

Renders a CadenceSpec into absolute-time Notes for two voices
(soprano = lowest voice index in spec.octaves, bass = highest).
Intermediate cadences (HC, IAC) and the final PAC alike are template
stamps; v1 has no separate closing generator.

Pitch realisation is L025-explicit: every MIDI pitch comes from an
explicit (degree, octave) pair -- the planner supplies one octave per
template note in spec.octaves -- via diatonic_pos_to_midi. Nothing is
inferred from proximity.

This module is a FACADE (M008 split): the template model + loader live in
cadence_template, the pure positional/pitch internals in
cadence_voice_geometry, and render_cadence + its stage helpers in
cadence_render_pipeline. The public names are re-imported here so every
external caller resolves the same module path unchanged.

Spec: docs/Tier4_Specs/cadence_renderer.md.
"""

from cadence.cadence_template import (
    CadenceTemplate,
    CadenceVoiceLine,
    load_cadence_template,
)
from cadence.cadence_voice_geometry import (
    _cadential_raise,
    _insert_suspension,
    _to_positions,
    _voice_raw,
)
from cadence.cadence_render_pipeline import (
    CADENCE_MIN_OCTAVE,
    render_cadence,
)
