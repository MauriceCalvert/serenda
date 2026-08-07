"""The register-layout family -- per-voice ranges + frame (surface_algebra.md S4.5).

`register_layout` is the (5) family: a table from a register name to a `SurfaceFrame` bundling the
per-bar `MelodyFrame` (reused verbatim from the melody core) and the per-voice sounding ranges. Two
entries ship: `keyboard_4voice` (voice 0 sings over a three-voice triad, voices 1-3) and `two_voice`
(voice 0 sings over a SINGLE bass line, voice 1) -- the STRICT 2-voice keyboard layout the operator's
standing rule requires (2026-07-17: everything is soprano + bass; a chord is one harmonic gesture, not
N voices). `two_voice` seats the bass in its PLANNING band (tessitura), matching the melody core's own
bass seat (`derive_bass`), so a `bass_line` accompaniment lands where the melody-core bass would.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Scoring
from figuration.melody_core.melody_skeleton import build_frame

from surface.surface_types import RegisterLayout, SurfaceFrame

_KEYBOARD4_ACC_VOICES: tuple[int, int, int] = (1, 2, 3)   # upper-inner, lower-inner, bass (L004)
_TWO_VOICE_BASS: int = 1                                   # the single bass voice (L004: below voice 0)
_CONTINUO_COMPANION: int = 1                               # the middle RH companion (L004: below voice 0)
_CONTINUO_BASS: int = 2                                    # the narrow root bass (L004: below the companion)
_LEAD_VOICE: int = 0


def keyboard_4voice(
    *, spec: FigurationSpec, scoring: Scoring, bar_length: Fraction, metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
) -> SurfaceFrame:
    """The harpsichord4 layout: voice 0 sings over a three-voice triad (voices 1-3), each accompaniment
    voice seated inside its own sounding range -- the arioso hand split, whose renderer was deleted
    with the arioso idiom (T1); the split itself survives here and in surface_voicing."""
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


def two_voice(
    *, spec: FigurationSpec, scoring: Scoring, bar_length: Fraction, metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
) -> SurfaceFrame:
    """The strict 2-voice keyboard layout: voice 0 sings over a SINGLE bass line (voice 1). The bass
    voice's range is its PLANNING band (tessitura), the band `derive_bass` seats within (a bass visits
    the bottom keys, it does not live there) -- so a `bass_line` accompaniment matches the melody core."""
    melody_frame = build_frame(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre, harmonic_grid=harmonic_grid,
    )
    bass_inst = scoring.assignments[_TWO_VOICE_BASS]
    ranges: dict[int, tuple[int, int]] = {
        _TWO_VOICE_BASS: (bass_inst.planning_low(), bass_inst.planning_high()),
    }
    return SurfaceFrame(
        melody_frame=melody_frame, ranges=ranges, lead_voice=_LEAD_VOICE,
        acc_voices=(_TWO_VOICE_BASS,),
    )


def continuo(
    *, spec: FigurationSpec, scoring: Scoring, bar_length: Fraction, metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
) -> SurfaceFrame:
    """The 3-voice continuo layout: voice 0 sings over ONE middle companion (voice 1) and a narrow root
    bass (voice 2). Each lower voice seats in its own PLANNING band (tessitura, like `two_voice`), so the
    companion lands strictly between the bass band and the lead's singing band -- register-ordered
    0 > 1 > 2 (continuo_realization.md S2.5). The companion voicer clamps its seat to this band AND to the
    dynamic bass-floor / lead-ceiling; the bass mirrors `bass_line`, seated in its low planning band."""
    melody_frame = build_frame(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre, harmonic_grid=harmonic_grid,
    )
    companion_inst = scoring.assignments[_CONTINUO_COMPANION]
    bass_inst = scoring.assignments[_CONTINUO_BASS]
    ranges: dict[int, tuple[int, int]] = {
        _CONTINUO_COMPANION: (companion_inst.planning_low(), companion_inst.planning_high()),
        _CONTINUO_BASS: (bass_inst.planning_low(), bass_inst.planning_high()),
    }
    return SurfaceFrame(
        melody_frame=melody_frame, ranges=ranges, lead_voice=_LEAD_VOICE,
        acc_voices=(_CONTINUO_COMPANION, _CONTINUO_BASS),
    )


register_layout: dict[str, RegisterLayout] = {
    "keyboard_4voice": keyboard_4voice,
    "two_voice": two_voice,
    "continuo": continuo,
}
