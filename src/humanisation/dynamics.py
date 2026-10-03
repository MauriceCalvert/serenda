"""Dynamics models: the per-note performance velocity.

The base velocity (the voice's nominal level) is scaled by a phrase
envelope, then five additive offsets are summed, and the whole set is
fitted into the instrument's velocity window (see `_fit_to_window`):

  phrase_envelope  — a bell curve: mf at the start, f at the peak, p at end
  metric_weight    — strong beats louder
  harmonic_tension — dissonance leans in, resolution releases
  contour          — a note above its OWN line's centre a touch louder (the line's
                     median pitch, never an absolute pitch: across an ensemble an
                     absolute reference made the higher instrument the louder one)
  balance          — thematic material brought forward (by TIME: every note inside
                     a thematic span, whichever voice plays it), and the melody part
                     -- only in a piece that marks no thematic material: where a
                     subject travels through the parts, a fixed melody part kept the
                     top voice forward throughout (operator 2026-10-03, the recorder
                     quartet)

The andante white-noise "touch variation" model is not yet built — permitted,
not forbidden: the 2026-06-22 operator ruling holds A005 bounds the engraved
music, not this performance pass, so render-time RNG may be added (plan C3).
"""
import math
import statistics
from dataclasses import replace

from common.constants import (
    HUMANISATION_CONTOUR_SPAN_SEMITONES,
    HUMANISATION_ENVELOPE_FALL,
    HUMANISATION_ENVELOPE_FLOOR,
    HUMANISATION_ENVELOPE_PEAK,
    HUMANISATION_ENVELOPE_RISE,
    HUMANISATION_PREPARED_VELOCITY_BOOST,
    HUMANISATION_RESOLUTION_VELOCITY_DROP,
    HUMANISATION_TENSION_AUDIBLE,
)
from humanisation.analysis import (
    FlagContribution,
    NoteContext,
    PerfNote,
    sum_flag_contributions,
)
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


def _tension_flag_rules() -> tuple[FlagContribution, ...]:
    """The two flag arms of harmonic-tension velocity: a resolution
    releases (drops), a prepared dissonance leans in (boosts). The
    continuous dissonance-tension term (tension * boost) is a scalar
    formula, applied separately in `_tension_offsets`."""
    return (
        FlagContribution(
            applies=lambda ctx: ctx.harmonic.is_resolution,
            amount=-HUMANISATION_RESOLUTION_VELOCITY_DROP),
        FlagContribution(
            applies=lambda ctx: ctx.harmonic.is_prepared_dissonance,
            amount=HUMANISATION_PREPARED_VELOCITY_BOOST),
    )


def _tension_offsets(contexts: list[NoteContext],
                     profile: DynamicsProfile) -> list[float]:
    boost: int = profile.harmonic_tension_boost
    rules: tuple[FlagContribution, ...] = _tension_flag_rules()
    offsets: list[float] = []
    for ctx in contexts:
        continuous: float = (
            round(ctx.harmonic.tension * boost)
            if ctx.harmonic.tension > HUMANISATION_TENSION_AUDIBLE else 0
        )
        offsets.append(continuous + sum_flag_contributions(ctx=ctx, rules=rules))
    return offsets


def _contour_offsets(notes: list[PerfNote],
                     profile: DynamicsProfile) -> list[int]:
    span: int = profile.contour_range
    centres: dict[int, float] = {
        voice: statistics.median(n.pitch for n in notes if n.voice == voice) for voice in {n.voice for n in notes}}
    offsets: list[int] = []
    for note in notes:
        normalized: float = (note.pitch - centres[note.voice]) \
            / HUMANISATION_CONTOUR_SPAN_SEMITONES
        normalized = max(-1.0, min(1.0, normalized))
        offsets.append(round(normalized * span))
    return offsets


def _balance_rules(profile: DynamicsProfile, thematic_piece: bool) -> tuple[FlagContribution, ...]:
    """Voice balance: thematic material brought forward, and the melody part where the piece marks no
    thematic material (*thematic_piece* False; module docstring)."""
    return (
        FlagContribution(
            applies=lambda ctx: ctx.voice.is_melody and not thematic_piece,
            amount=profile.voice_balance_melody),
        FlagContribution(
            applies=lambda ctx: ctx.voice.is_thematic,
            amount=profile.voice_balance_thematic),
    )


def _balance_offsets(contexts: list[NoteContext],
                     profile: DynamicsProfile) -> list[float]:
    rules: tuple[FlagContribution, ...] = _balance_rules(
        profile, any(ctx.voice.is_thematic for ctx in contexts))
    return [
        sum_flag_contributions(ctx=ctx, rules=rules) for ctx in contexts
    ]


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
    tension: list[float] = _tension_offsets(contexts, dynamics)
    contour: list[int] = _contour_offsets(notes, dynamics)
    balance: list[float] = _balance_offsets(contexts, dynamics)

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
