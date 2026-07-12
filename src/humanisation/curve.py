"""ControlCurve: the time-within-note expressive dimension (perf-render spec 1).

A piecewise-linear control expressed as breakpoints, not dense samples. The
value is abstract intensity in [0, 1]; the target adapter maps it to a concrete
MIDI range (a velocity sampled at onset for a plucked target, a CC stream for a
sustained one). A single breakpoint is a constant curve -- that is how the
keyboard's "one value" is expressed in the general type, the unification the
whole performance-render design turns on.

See docs/Tier3_Design/performance_render_model.md and
docs/Tier4_Specs/performance_render.md.
"""
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import NamedTuple, Protocol

from common.constants import MIDI_DATA_MAX


class Breakpoint(NamedTuple):
    """One breakpoint of a ControlCurve: an `onset` in whole-note units and a
    `value` of abstract intensity in [0.0, 1.0] (L015: a named pair, not a bare
    tuple)."""

    onset: Fraction
    value: float


@dataclass(frozen=True)
class ControlCurve:
    """A piecewise-linear control over whole-note time.

    `points` MUST be non-empty and strictly increasing in `onset`, with every
    `value` in [0.0, 1.0]. The invariants are asserted at construction so a
    malformed curve never reaches the emitter (CLAUDE.md Coding: throw where the
    fix is obvious)."""

    points: tuple[Breakpoint, ...]

    def __post_init__(self) -> None:
        assert self.points, (
            "ControlCurve.points must be non-empty; a single breakpoint is a "
            "constant curve (the keyboard's one sampled value)"
        )
        prev: Fraction | None = None
        for bp in self.points:
            assert 0.0 <= bp.value <= 1.0, (
                f"ControlCurve value {bp.value} at onset {bp.onset} is outside "
                f"[0.0, 1.0]; the curve is abstract intensity in [0, 1] and the "
                f"target maps it to a MIDI range"
            )
            assert prev is None or bp.onset > prev, (
                f"ControlCurve.points must be strictly increasing in onset; "
                f"onset {bp.onset} does not exceed the previous onset {prev}"
            )
            prev = bp.onset

    def sample(self, t: Fraction) -> float:
        """Value at `t` by linear interpolation between breakpoints; held flat
        before the first breakpoint and after the last. A single-breakpoint
        curve is constant everywhere."""
        points: tuple[Breakpoint, ...] = self.points
        first: Breakpoint = points[0]
        if t <= first.onset:
            return first.value
        last: Breakpoint = points[-1]
        if t >= last.onset:
            return last.value
        for left, right in zip(points, points[1:]):
            if t <= right.onset:
                span: Fraction = right.onset - left.onset  # > 0 by invariant
                ratio: float = float((t - left.onset) / span)
                return left.value + ratio * (right.value - left.value)
        return last.value  # unreachable: the t >= last.onset guard covers it


def constant_curve(value: float, onset: Fraction = Fraction(0)) -> ControlCurve:
    """A constant (single-breakpoint) curve -- the keyboard's degenerate case,
    where a flat curve and a shaped curve collapse to the same sampled value."""
    return ControlCurve(points=(Breakpoint(onset=onset, value=value),))


# ---------------------------------------------------------------------------
# The per-voice dynamic curve (perf-render spec/design P2).
#
# One abstract intensity per voice over the whole piece: a polyline through the
# note onsets whose breakpoint value at each onset IS that note's performance
# velocity / 127 -- so `sample(onset)` reproduces today's exact velocity (the
# byte-identity anchor) and a velocity-mode (keyboard) target loses nothing,
# while a cc-mode (sustained) target reads the whole curve. Because the
# velocities already carry the five dynamics models' shaping (phrase envelope,
# metric, tension, contour, balance), the polyline IS the phrase contour, and it
# hands off continuously across a connected line (no re-attack dip). On TOP of
# that contour, a sustained note SETTLES within itself: it holds the attack level
# then tapers, and NEVER swells above the onset. A bowed/blown note loses energy
# as it sounds, so a held note must grow softer, not louder (operator ear
# 2026-07-12: under the former +15% mid-note messa-di-voce bloom a held VPO violin
# note crescendoed as it lengthened -- exactly the "per-note swell on every note"
# wah-wah failure mode the old model named but fell into). The within-note
# envelope is therefore a decay, never a bloom.
# ---------------------------------------------------------------------------

_SETTLE_MIN_DURATION: Fraction = Fraction(3, 8)   # dotted quarter and longer
_SETTLE_POSITION: Fraction = Fraction(19, 20)     # the taper point, at the note's very end
_SETTLE_FACTOR: float = 0.82                      # taper to ~82% of the onset level


class DynamicEvent(Protocol):
    """The slice of a performed event the dynamic-curve builder reads. The
    writer's `_Event` satisfies it structurally (channel == voice), so the curve
    is built from the SAME post-humanise, post-reprise events the emitter writes
    -- the CC stream aligns with the notes by construction."""

    onset: Fraction
    duration: Fraction
    channel: int
    velocity: int


def _clamp_unit(value: float) -> float:
    return min(1.0, max(0.0, value))


def _voice_breakpoints(
    onsets_sorted: list[Fraction],
    by_onset: dict[Fraction, tuple[int, Fraction]],
) -> tuple[Breakpoint, ...]:
    """The breakpoints for one voice: a contour anchor at every onset, plus a
    within-note SETTLE (a single taper point below the onset level) inside each
    sustained note, so a held note loses energy rather than swelling. Short notes
    carry only their onset anchor (the wah-wah guard). The taper point sits before
    the next onset, so a connected note decays through its body then hands off over
    the last sliver of its span; an exposed note rings out softer into the rest."""
    points: list[Breakpoint] = []
    count: int = len(onsets_sorted)
    for i, onset in enumerate(onsets_sorted):
        velocity, duration = by_onset[onset]
        level: float = _clamp_unit(velocity / MIDI_DATA_MAX)
        points.append(Breakpoint(onset=onset, value=level))   # phrase-contour anchor
        next_onset: Fraction | None = (
            onsets_sorted[i + 1] if i + 1 < count else None
        )
        sound_end: Fraction = onset + duration
        upper: Fraction = (
            sound_end if next_onset is None else min(sound_end, next_onset)
        )
        if duration < _SETTLE_MIN_DURATION or upper <= onset:
            continue
        span: Fraction = upper - onset
        points.append(Breakpoint(
            onset=onset + span * _SETTLE_POSITION,
            value=_clamp_unit(level * _SETTLE_FACTOR),
        ))
    return tuple(points)


def build_dynamic_curves(
    events: Sequence[DynamicEvent],
) -> dict[int, ControlCurve]:
    """Build the per-voice dynamic ControlCurve from performed events. Same-onset
    events in one voice collapse to the top velocity / longest duration (a
    chord's top-of-texture). Voices with no events produce no curve."""
    by_voice: dict[int, dict[Fraction, tuple[int, Fraction]]] = {}
    for ev in events:
        per_onset: dict[Fraction, tuple[int, Fraction]] = by_voice.setdefault(
            ev.channel, {})
        existing: tuple[int, Fraction] | None = per_onset.get(ev.onset)
        if existing is None:
            per_onset[ev.onset] = (ev.velocity, ev.duration)
        else:
            per_onset[ev.onset] = (
                max(existing[0], ev.velocity),
                max(existing[1], ev.duration),
            )
    curves: dict[int, ControlCurve] = {}
    for voice, per_onset in by_voice.items():
        onsets_sorted: list[Fraction] = sorted(per_onset)
        breakpoints: tuple[Breakpoint, ...] = _voice_breakpoints(
            onsets_sorted=onsets_sorted, by_onset=per_onset)
        if breakpoints:
            curves[voice] = ControlCurve(points=breakpoints)
    return curves

