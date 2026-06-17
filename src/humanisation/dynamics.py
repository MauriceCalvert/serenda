"""Dynamics models: the per-note performance velocity.

The base velocity (the voice's nominal level) is scaled by a phrase
envelope, then five additive offsets are summed and the result is clamped
to the instrument's velocity window:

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


def apply_dynamics(notes: list[PerfNote], contexts: list[NoteContext],
                   profile: HumanisationProfile,
                   intensity: float) -> list[PerfNote]:
    """Set the performance velocity. `intensity` in [0, 1] lerps the final
    value from the flat base toward the fully-shaped value, so the dynamic
    relief can be dialled down without retuning every coefficient."""
    dynamics: DynamicsProfile = profile.dynamics
    envelope: list[float] = _envelope(contexts, dynamics)
    metric: list[int] = _metric_offsets(contexts, dynamics)
    tension: list[int] = _tension_offsets(contexts, dynamics)
    contour: list[int] = _contour_offsets(notes, dynamics)
    balance: list[int] = _balance_offsets(contexts, dynamics)

    result: list[PerfNote] = []
    for i, note in enumerate(notes):
        base: int = note.velocity
        shaped: float = (
            base * envelope[i]
            + metric[i] + tension[i] + contour[i] + balance[i]
        )
        scaled: float = base + intensity * (shaped - base)
        velocity: int = max(
            dynamics.velocity_min, min(dynamics.velocity_max, round(scaled)))
        result.append(replace(note, velocity=velocity))
    return result
