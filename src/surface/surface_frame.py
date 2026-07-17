"""The register-layout family -- per-voice ranges + frame (surface_algebra.md S4.5).

`register_layout` is the (5) family: a table from a register name to a `SurfaceFrame` bundling the
per-bar `MelodyFrame` (reused verbatim from the melody core) and the per-voice sounding ranges. The
arioso's `harpsichord4` hand split is the seed entry (`keyboard_4voice`): voice 0 sings, voices 1-3
seat the pulsing triad, each inside its own sounding range. A two-voice / trio register is the next
entry (S7.4: freeze after a second user); only the entry both current users exercise is registered,
so no untested table row ships (E007).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Scoring
from figuration.melody_core.melody_skeleton import build_frame

from surface.surface_types import RegisterLayout, SurfaceFrame

_KEYBOARD4_ACC_VOICES: tuple[int, int, int] = (1, 2, 3)   # upper-inner, lower-inner, bass (L004)
_LEAD_VOICE: int = 0


def keyboard_4voice(
    *, spec: FigurationSpec, scoring: Scoring, bar_length: Fraction, metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
) -> SurfaceFrame:
    """The harpsichord4 layout: voice 0 sings over a three-voice triad (voices 1-3), each accompaniment
    voice seated inside its own sounding range (the arioso hand split, arioso_renderer.py:66)."""
    melody_frame = build_frame(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre, harmonic_grid=harmonic_grid,
    )
    ranges: dict[int, tuple[int, int]] = {
        v: (scoring.assignments[v].sounding_low, scoring.assignments[v].sounding_high)
        for v in _KEYBOARD4_ACC_VOICES
    }
    return SurfaceFrame(
        melody_frame=melody_frame, ranges=ranges, lead_voice=_LEAD_VOICE,
        acc_voices=_KEYBOARD4_ACC_VOICES,
    )


register_layout: dict[str, RegisterLayout] = {
    "keyboard_4voice": keyboard_4voice,
}
