"""Reachable-octave reseat of the final cadence against its realised predecessor.

Finding #0150 (D002: constraints propagate upward). The cadence stamps render
BEFORE the adaptive episodes -- the #0008 seam contract reads their opening
verticals -- so a cadence's bass octave is fixed before the episode preceding it
is realised. When a voice that led the last episode's UPPER line (a voice
exchange) then grounds as the cadence bass, the entry seam can exceed the
actuator's physical leap ceiling (L003, the piece checker's `physical_leap`
fault). This finalises the final cadence's whole-octave placement once its
predecessor exists, re-rendering the stamp from the corrected spec -- never
patching a realised pitch (D008). It fires only on a breach, so a reachable
cadence is byte-identical, and the final cadence is the last section, so a reseat
cannot open a new trailing seam.
"""
from dataclasses import replace
from fractions import Fraction

from cadence.cadence_renderer import render_cadence
from common.constants import CADENCE_TEMPLATES_PATH
from common.domain import (
    CadenceSpec,
    FormalPlan,
    HarmonicGrid,
    Note,
    ResolvedBrief,
    Scoring,
)
from driver_sections import _last_vertical_before

# The whole-octave shifts a reseat may try either way (four octaves each side
# covers every real keyboard compass at any planner anchor).
_MAX_SEAM_SHIFT_OCTAVES: int = 4


def _seam_octave_shift(
    *,
    pitches: list[int],
    prev_pitch: int,
    max_leap: int,
    compass: tuple[int, int],
) -> int:
    """The minimal whole-octave shift (signed, in octaves) that brings this
    voice's opening note (`pitches[0]`) within *max_leap* of the realised
    predecessor *prev_pitch* while keeping EVERY note of the line in *compass*;
    0 when the seam is already within the ceiling, or when no shift both fits the
    compass and closes the seam (a genuine conflict the checker still reports).
    Whole-octave, so the line's internal intervals are preserved (L025)."""
    if abs(pitches[0] - prev_pitch) <= max_leap:
        return 0
    lo, hi = compass
    best: tuple[int, int, int] | None = None  # (|k|, gap, k)
    span: int = _MAX_SEAM_SHIFT_OCTAVES
    for k in range(-span, span + 1):
        if k == 0 or not all(lo <= p + 12 * k <= hi for p in pitches):
            continue
        gap: int = abs(pitches[0] + 12 * k - prev_pitch)
        if gap <= max_leap and (best is None or (abs(k), gap, k) < best):
            best = (abs(k), gap, k)
    return best[2] if best is not None else 0


def _reachable_cadence_spec(
    *,
    spec: CadenceSpec,
    prev: dict[int, int],
    voice_max_leap: dict[int, int | None],
    compass: dict[int, tuple[int, int]],
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
) -> CadenceSpec | None:
    """A copy of *spec* whose per-voice octaves are whole-octave-shifted so every
    voice's opening note lands within its actuator's physical leap ceiling of the
    realised predecessor *prev* (#0150, L003); None when no voice needs a shift.
    The ceiling is the SAME `VoiceCapability.max_leap` the checker enforces (L017);
    the corrected octaves are re-rendered, never a patched surface (D008)."""
    current: list[Note] = render_cadence(
        spec=spec, metre=metre, templates_path=CADENCE_TEMPLATES_PATH,
        harmonic_grid=harmonic_grid, scoring=scoring,
    )
    by_voice: dict[int, list[int]] = {}
    for n in sorted(current, key=lambda note: (note.onset, note.voice)):
        by_voice.setdefault(n.voice, []).append(n.pitch)
    shifts: dict[int, int] = {}
    for v, octs in spec.octaves.items():
        ceiling: int | None = voice_max_leap.get(v)
        if ceiling is None or v not in prev or v not in by_voice:
            continue
        k: int = _seam_octave_shift(
            pitches=by_voice[v], prev_pitch=prev[v],
            max_leap=ceiling, compass=compass[v],
        )
        if k != 0:
            shifts[v] = k
    if not shifts:
        return None
    new_octaves: dict[int, list[int]] = {
        v: [o + shifts.get(v, 0) for o in octs] for v, octs in spec.octaves.items()
    }
    return replace(spec, octaves=new_octaves)


def reseat_cadence_seams(
    *,
    plan: FormalPlan,
    brief: ResolvedBrief,
    scoring: Scoring,
    all_notes: list[Note],
    tracer: object,
) -> None:
    """Finalise the final cadence's octave from its realised predecessor (#0150).

    Re-seats every voice's whole-octave placement so its entry seam stays within
    the actuator's physical leap ceiling, then re-renders the stamp and replaces
    its provisional notes in *all_notes* in place. A no-op on a reachable cadence
    (byte-identical), and a no-op on a genre with NO shared cadence (#0161)."""
    # A through-composed genre whose only close is internal to its own body (the
    # fortspinnung tour's own PAC) takes ZERO shared cadences -- plan_spine returns
    # [] -- so there is no final cadence stamp to finalise. Early-return before the
    # empty max() below (#0161: an unguarded max(plan.cadences) crashed every
    # zero-shared-cadence compose, e.g. compose_fortspinnung).
    if not plan.cadences:
        return
    voice_max_leap: dict[int, int | None] = {
        v: cap.max_leap for v, cap in scoring.voice_capabilities().items()
    }
    compass: dict[int, tuple[int, int]] = scoring.voice_compass()
    bl: Fraction = plan.bar_length
    final: CadenceSpec = max(plan.cadences, key=lambda c: c.bar)
    c_start: Fraction = (final.bar - final.bars) * bl
    c_end: Fraction = final.bar * bl
    prev: dict[int, int] | None = _last_vertical_before(
        notes=all_notes, boundary=c_start,
    )
    if prev is None:
        return
    new_spec: CadenceSpec | None = _reachable_cadence_spec(
        spec=final, prev=prev, voice_max_leap=voice_max_leap, compass=compass,
        metre=brief.metre, harmonic_grid=plan.harmonic_grid, scoring=scoring,
    )
    if new_spec is None:
        return
    new_notes: list[Note] = render_cadence(
        spec=new_spec, metre=brief.metre, templates_path=CADENCE_TEMPLATES_PATH,
        harmonic_grid=plan.harmonic_grid, scoring=scoring,
    )
    all_notes[:] = [
        n for n in all_notes if not (c_start <= n.onset < c_end)
    ] + new_notes
    tracer.trace_decision(
        f"L2 Cadence bar {final.bar}: octave reseated so every entry seam "
        f"stays within the actuator physical leap ceiling (#0150, D002)"
    )
