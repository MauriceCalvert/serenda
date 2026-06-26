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
# that contour, an exposed sustained note gets a within-note messa di voce -- a
# modulation, NOT a per-note swell on every note (the wah-wah failure mode).
# ---------------------------------------------------------------------------

_BLOOM_MIN_DURATION: Fraction = Fraction(3, 8)   # dotted quarter and longer
_BLOOM_PEAK_POSITION: Fraction = Fraction(1, 2)  # peak at the note's middle
_BLOOM_TAIL_POSITION: Fraction = Fraction(9, 10)  # taper near the end
_BLOOM_PEAK_GAIN: float = 1.15                   # peak ~15% above the onset level
_BLOOM_TAIL_FACTOR: float = 0.80                 # taper to ~80% of the onset level
# A silent gap after the note shorter than this fraction of its sounded length
# reads as connected (the next note hands off): no closing taper, so there is no
# dip before the re-attack -- the slur-hand-off model of design 3.
_BLOOM_CONNECT_GAP_RATIO: Fraction = Fraction(1, 2)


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
    messa-di-voce bloom inside each exposed sustained note."""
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
        if duration < _BLOOM_MIN_DURATION or upper <= onset:
            continue
        span: Fraction = upper - onset
        gap_after: Fraction | None = (
            None if next_onset is None else next_onset - sound_end
        )
        exposed: bool = (
            gap_after is None
            or gap_after >= duration * _BLOOM_CONNECT_GAP_RATIO
        )
        points.append(Breakpoint(
            onset=onset + span * _BLOOM_PEAK_POSITION,
            value=_clamp_unit(level * _BLOOM_PEAK_GAIN),
        ))
        if exposed:
            points.append(Breakpoint(
                onset=onset + span * _BLOOM_TAIL_POSITION,
                value=_clamp_unit(level * _BLOOM_TAIL_FACTOR),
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

