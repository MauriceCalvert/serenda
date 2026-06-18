"""Dynamics models: the per-note performance velocity.

The base velocity (the voice's nominal level) is scaled by a phrase
envelope, then five additive offsets are summed, and the whole set is
fitted into the instrument's velocity window (see `_fit_to_window`):

  phrase_envelope  — a bell curve: mf at the start, f at the peak, p at end
  metric_weight    — strong beats louder
  harmonic_tension — dissonance leans in, resolution releases
  contour          — higher notes a touch louder
  balance          — melody and thematic material brought forward

The andante white-noise "touch variation" model is omitted (RNG; A005).
"""
import math
from dataclasses import replace

from common.constants import (
    HUMANISATION_CONTOUR_REFERENCE_PITCH,
    HUMANISATION_CONTOUR_SPAN_SEMITONES,
    HUMANISATION_ENVELOPE_FALL,
    HUMANISATION_ENVELOPE_FLOOR,
    HUMANISATION_ENVELOPE_PEAK,
    HUMANISATION_ENVELOPE_RISE,
    HUMANISATION_PREPARED_VELOCITY_BOOST,
    HUMANISATION_RESOLUTION_VELOCITY_DROP,
    HUMANISATION_TENSION_AUDIBLE,
)
from humanisation.analysis import NoteContext, PerfNote
from humanisation.profile import DynamicsProfile, HumanisationProfile


def _envelope(contexts: list[NoteContext],
              profile: DynamicsProfile) -> list[float]:
    peak: float = profile.phrase_peak_position
    strength: float = profile.phrase_envelope_strength
    multipliers: list[float] = []
    for ctx in contexts:
        pos: float = ctx.phrase.position_in_phrase
        if pos < peak:
            t: float = pos / peak if peak > 0.0 else 1.0
            base: float = HUMANISATION_ENVELOPE_FLOOR + \
                HUMANISATION_ENVELOPE_RISE * math.sin(t * math.pi / 2)
        else:
            span: float = max(1.0 - peak, 1e-9)
            t = (pos - peak) / span
            base = HUMANISATION_ENVELOPE_PEAK - \
                HUMANISATION_ENVELOPE_FALL * math.sin(t * math.pi / 2)
        multipliers.append(1.0 + (base - 1.0) * strength)
    return multipliers


def _metric_offsets(contexts: list[NoteContext],
                    profile: DynamicsProfile) -> list[int]:
    span: int = profile.metric_weight_range
    return [
        round((ctx.metric.metric_weight - 0.5) * 2 * span)
        for ctx in contexts
    ]


def _tension_offsets(contexts: list[NoteContext],
                     profile: DynamicsProfile) -> list[int]:
    boost: int = profile.harmonic_tension_boost
    offsets: list[int] = []
    for ctx in contexts:
        value: int = 0
        if ctx.harmonic.tension > HUMANISATION_TENSION_AUDIBLE:
            value += round(ctx.harmonic.tension * boost)
        if ctx.harmonic.is_resolution:
            value -= HUMANISATION_RESOLUTION_VELOCITY_DROP
        if ctx.harmonic.is_prepared_dissonance:
            value += HUMANISATION_PREPARED_VELOCITY_BOOST
        offsets.append(value)
    return offsets


def _contour_offsets(notes: list[PerfNote],
                     profile: DynamicsProfile) -> list[int]:
    span: int = profile.contour_range
    offsets: list[int] = []
    for note in notes:
        normalized: float = (note.pitch - HUMANISATION_CONTOUR_REFERENCE_PITCH) \
            / HUMANISATION_CONTOUR_SPAN_SEMITONES
        normalized = max(-1.0, min(1.0, normalized))
        offsets.append(round(normalized * span))
    return offsets


def _balance_offsets(contexts: list[NoteContext],
                     profile: DynamicsProfile) -> list[int]:
    offsets: list[int] = []
    for ctx in contexts:
        value: int = 0
        if ctx.voice.is_melody:
            value += profile.voice_balance_melody
        if ctx.voice.is_thematic:
            value += profile.voice_balance_thematic
        offsets.append(value)
    return offsets


def _fit_to_window(raws: list[float], vmin: int, vmax: int) -> list[float]:
    """Map raw expressive velocities into [vmin, vmax] preserving order, so
    the dynamic shaping survives instead of being flattened against the
    ceiling (finding 0039).

    A relief that already fits the window is *slid* in unchanged — never
    stretched, which would amplify the shaping back into blatancy. Only a
    spread wider than the window is linearly compressed. The fit is global
    (one mapping for all voices) so the inter-voice balance is preserved;
    a per-voice fit would give every voice the full window and erase it.
    """
    lo: float = min(raws)
    hi: float = max(raws)
    window: float = vmax - vmin
    span: float = hi - lo
    if span <= window:
        shift: float = 0.0
        if hi > vmax:
            shift = vmax - hi
        elif lo < vmin:
            shift = vmin - lo
        return [r + shift for r in raws]
    scale: float = window / span
    return [vmin + (r - lo) * scale for r in raws]


def apply_dynamics(notes: list[PerfNote], contexts: list[NoteContext],
                   profile: HumanisationProfile,
                   intensity: float) -> list[PerfNote]:
    """Set the performance velocity. `intensity` in [0, 1] lerps each note
    from its flat base toward the fully-shaped value; the shaped set is
    then fitted into the instrument window (`_fit_to_window`) rather than
    hard-clamped, so the relief is never flattened against the ceiling."""
    if not notes:
        return []
    dynamics: DynamicsProfile = profile.dynamics
    vmin: int = dynamics.velocity_min
    vmax: int = dynamics.velocity_max
    envelope: list[float] = _envelope(contexts, dynamics)
    metric: list[int] = _metric_offsets(contexts, dynamics)
    tension: list[int] = _tension_offsets(contexts, dynamics)
    contour: list[int] = _contour_offsets(notes, dynamics)
    balance: list[int] = _balance_offsets(contexts, dynamics)

    raws: list[float] = []
    for i, note in enumerate(notes):
        # Anchor on the in-window base: a nominal level outside the
        # instrument's range is lifted/lowered to the edge before shaping.
        anchored: float = float(max(vmin, min(vmax, note.velocity)))
        shaped: float = (
            anchored * envelope[i]
            + metric[i] + tension[i] + contour[i] + balance[i]
        )
        raws.append(anchored + intensity * (shaped - anchored))

    fitted: list[float] = _fit_to_window(raws, vmin, vmax)
    return [
        replace(note, velocity=max(vmin, min(vmax, round(value))))
        for note, value in zip(notes, fitted)
    ]
