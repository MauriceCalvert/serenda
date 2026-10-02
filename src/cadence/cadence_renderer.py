"""Cadence renderer -- formulaic stamps from data/cadences/templates.yaml.

Renders a CadenceSpec into absolute-time Notes for two voices
(soprano = the first key of spec.octaves, bass = the second: the planner keys them
the formation's first part, then its foundation -- the parts core's K6,
nvoice_parts.md S10.6 item 155).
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

from common.domain_part_homes import NO_HOMES, PartHomes
from pathlib import Path

from common.domain import CadenceSpec, HarmonicGrid, Note, Scoring

from cadence.cadence_gesture_render import render_retrieved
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
    render_cadence as _render_template_cadence,
)



def render_cadence(
    spec: CadenceSpec,
    metre: tuple[int, int],
    templates_path: Path,
    harmonic_grid: HarmonicGrid | None = None,
    scoring: Scoring | None = None,
    homes: PartHomes = NO_HOMES,
) -> list[Note]:
    """Render a CadenceSpec into absolute-time Notes. *homes* are the piece's drawn part homes
    (`planner.part_home_draw.draw_part_homes`; empty on a formation that draws none), where a
    retrieved final's per-line close seats each part (O.1c); `render_retrieved` refuses a scoring
    whose formation draws homes when none are passed, so the default cannot hide an omission.

    A RETRIEVED running final (operator ruling 2026-08-21, cadence_redesign.md
    sec 11) is a real Bach gesture -- it dispatches to cadence_gesture_render,
    bypassing the template machinery. Every other cadence is a template stamp
    rendered by cadence_render_pipeline. This dispatch is the single public
    entry every caller resolves through the facade."""
    if spec.retrieved is not None:
        assert scoring is not None, (
            "a retrieved final needs scoring to seat its register")
        return render_retrieved(spec=spec, metre=metre, scoring=scoring, homes=homes)
    return _render_template_cadence(
        spec=spec, metre=metre, templates_path=templates_path,
        harmonic_grid=harmonic_grid, scoring=scoring,
    )
