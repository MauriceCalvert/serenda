"""The phrase breath's GEOMETRY in time, to his exemplar (the BR design's S4.1): the span S (the landing and the
release), the release R, the landing t, the thinning comma's arrival a and the approach's start P.

His exemplar (`invention_C_1008` bars 17 and 26, 4/4 at crotchet = 93) lands on the half bar, holds and is silent for
its last quaver: span 1.29 s, hold : release 3 : 1. So S is sized in FELT beats (`theory.tempo_notation.
felt_beat_length`): at least the bar's second half where W holds it, the count nearest the exemplar's 1.29 s, never
over twice it (2.58 s), never past W's chord change; R is the legal value nearest a quarter of S, never under a
quarter second, never over half of S. Exact Fractions through the one clock (`theory.tempo_seconds.seconds_of`).

`assert_span` and `assert_release` state the rule as checks, so a span or a release off it is refused (L030). Where
no span or no release can serve a window at the piece's tempo (the bar's second half over the cap, a span too short
for a heard silence), the sizing functions answer None, never a value off the rule: the phrase end is then UNSUITABLE
(`planner.phrase_breath_suit`) and the walk moves on -- no breath, and no refused piece.
"""
from __future__ import annotations

import math
from fractions import Fraction

from common.constants import VALID_DURATIONS
from common.constants_breath import (
    BREATH_RELEASE_FLOOR_SECONDS,
    BREATH_RELEASE_SHARE,
    BREATH_SPAN_CAP_SECONDS,
    BREATH_TIER_COMMA,
    BREATH_TIER_THINNING,
    EXEMPLAR_SPAN_SECONDS,
)
from theory.tempo_seconds import seconds_of


def _counts(*, felt: Fraction, bar_length: Fraction, room: Fraction, tempo_bpm: int) -> tuple[int, int, int]:
    """(the least felt-beat count the bar's second half asks where W holds it, the most W holds, the most under the
    cap)."""
    per_bar, fits = int(bar_length / felt), int(room // felt)
    capped = max((k for k in range(1, fits + 1) if seconds_of(duration=k * felt, tempo_bpm=tempo_bpm)
                  <= BREATH_SPAN_CAP_SECONDS), default=0)
    return min(math.ceil(per_bar / 2), fits), min(per_bar, fits), capped


def span_of(*, felt: Fraction, bar_length: Fraction, room: Fraction, tempo_bpm: int) -> Fraction | None:
    """S in a window of *room*: k felt beats, k from the bar's second half up to the bar (both within W), the k nearest
    the exemplar's span under the cap. None where even the bar's second half (within W) is over the cap: a shorter
    span would land past the bar's half and a longer one over twice the exemplar, so no span is off the rule."""
    least, most, capped = _counts(felt=felt, bar_length=bar_length, room=room, tempo_bpm=tempo_bpm)
    if capped < max(least, 1):
        return None
    k = min(range(least, min(most, capped) + 1),
            key=lambda k: (abs(seconds_of(duration=k * felt, tempo_bpm=tempo_bpm) - EXEMPLAR_SPAN_SECONDS), k))
    assert_span(span=k * felt, felt=felt, bar_length=bar_length, room=room, tempo_bpm=tempo_bpm)
    return k * felt


def assert_span(*, span: Fraction, felt: Fraction, bar_length: Fraction, room: Fraction, tempo_bpm: int) -> None:
    """Refuse a span off S4.1's rule: off whole felt beats, past W's chord change, over the cap, or landing later than
    the bar's half where W lets it land there (a third beat of a triple bar, a fourth of a 4/4 bar) -- the cap never
    shrinks it below the half: where the half is over the cap there is no span (`span_of`)."""
    least, _most, _capped = _counts(felt=felt, bar_length=bar_length, room=room, tempo_bpm=tempo_bpm)
    assert span > 0 and span % felt == 0 and span <= room, (
        f"the span {span} is not whole felt beats ({felt}) within its window {room}: the landing would fall off the "
        f"felt beat or cross the window's chord change")
    assert seconds_of(duration=span, tempo_bpm=tempo_bpm) <= BREATH_SPAN_CAP_SECONDS, (
        f"the span {span} lasts {float(seconds_of(duration=span, tempo_bpm=tempo_bpm)):.2f} s at q={tempo_bpm}, over "
        f"twice the exemplar's {float(EXEMPLAR_SPAN_SECONDS):.2f} s")
    assert span >= least * felt, (
        f"the span {span} lands later than the bar's half (at least {least} felt beats of {felt} within W): a landing "
        f"on the third beat of a triple bar or the fourth of a 4/4 bar is refused (S4.1), and the cap never shrinks it")


def release_of(*, span: Fraction, tempo_bpm: int) -> Fraction | None:
    """R: the legal value nearest a quarter of *span*, at least a quarter second, at most half the span (the longer of
    two equally near). None where no legal release of a quarter second fits half the span."""
    heard = [v for v in VALID_DURATIONS if v <= span / 2
             and seconds_of(duration=v, tempo_bpm=tempo_bpm) >= BREATH_RELEASE_FLOOR_SECONDS]
    if not heard:
        return None
    release = min(heard, key=lambda v: (abs(v - span * BREATH_RELEASE_SHARE), -v))
    assert_release(release=release, span=span, tempo_bpm=tempo_bpm)
    return release


def assert_release(*, release: Fraction, span: Fraction, tempo_bpm: int) -> None:
    """Refuse a release off S4.1's rule: no legal value, under a quarter second, or over half the span."""
    assert release in VALID_DURATIONS and release <= span / 2, (
        f"the release {release} is no legal value at most half the span {span}")
    assert seconds_of(duration=release, tempo_bpm=tempo_bpm) >= BREATH_RELEASE_FLOOR_SECONDS, (
        f"the release {release} lasts {float(seconds_of(duration=release, tempo_bpm=tempo_bpm)):.3f} s at "
        f"q={tempo_bpm}, under the {float(BREATH_RELEASE_FLOOR_SECONDS)} s a silence needs to be heard")


def landing_of(*, tier: str, window_start: Fraction, barline: Fraction, felt: Fraction, bar_length: Fraction,
               tempo_bpm: int) -> tuple[Fraction, Fraction | None, Fraction] | None:
    """(t, a, S) in the last window [*window_start*, *barline*): a full comma lands at W's start and spans W; a thinning
    comma arrives at W's start and lands a span inside the window's last felt beats after it; a plain breath lands a
    span before the barline. None where no span off the rule fits under the cap (`span_of`)."""
    if tier == BREATH_TIER_COMMA:
        return window_start, None, barline - window_start
    room = barline - window_start - (felt if tier == BREATH_TIER_THINNING else 0)
    span = span_of(felt=felt, bar_length=bar_length, room=room, tempo_bpm=tempo_bpm)
    if span is None:
        return None
    return barline - span, window_start if tier == BREATH_TIER_THINNING else None, span


def approach_of(*, approach_window_start: Fraction, into: Fraction, span: Fraction) -> Fraction:
    """P: one span before *into* (the landing, or a thinning comma's arrival), never before the approach window."""
    return max(approach_window_start, into - span)
