"""Falsifiable tests for the cantabile arioso idiom (docs/Tier3_Design/arioso_prelude.md).

The arioso is a SURFACE IDIOM on the periodic circle-of-fifths spine: a singing line
(subject-generator head over sustained/melisma/sigh rhythm) over a single harmonic
bass line (strictly 2-voice, operator 2026-07-17). These tests pin the load-bearing
properties and ship the reject fixtures a falsifiable check needs.
"""
from fractions import Fraction

import pytest

from common.domain import AriosoPlan
from driver import compose
from figuration.arioso_rhythm import _BAR_PATTERNS, arioso_rhythm

_BRIEF: dict = {"genre": "arioso", "home_key": "Am", "seed": 1000}


def _compose(**kw):
    """The mechanical (byte-reproducible) arioso surface -- humanise off, trace off."""
    return compose(
        {**_BRIEF, **kw}, output_dir=None, trace=False, humanise_profile=None,
        total_bars=28, tempo_bpm=66,
    )


def check_arioso_renders_two_voices() -> None:
    # STRICTLY 2-voice (operator 2026-07-17): the singing cantabile line (voice 0) over a single
    # harmonic bass line (voice 1) -- the former harpsichord4 pulsing triad is reverted to `bass_line`.
    result = _compose()
    voices: set[int] = {n.voice for n in result.notes}
    assert voices == {0, 1}, (
        f"the arioso is a melody + a single bass line -- two voices; got {sorted(voices)}"
    )


def check_arioso_is_deterministic_per_seed() -> None:
    a = _compose()
    b = _compose()
    ta = [(n.onset, n.pitch, n.duration, n.voice) for n in a.notes]
    tb = [(n.onset, n.pitch, n.duration, n.voice) for n in b.notes]
    assert ta == tb, "the engraved arioso must be byte-reproducible per seed (A005)"


def _sustained_vs_burst(durations: list[Fraction]) -> tuple[Fraction, Fraction]:
    """Total sustained (>= a quarter) vs burst (< a quarter) duration."""
    sustained: Fraction = sum((d for d in durations if d >= Fraction(1, 4)), Fraction(0))
    burst: Fraction = sum((d for d in durations if d < Fraction(1, 4)), Fraction(0))
    return sustained, burst


def check_arioso_melody_is_cantabile_sustained_led() -> None:
    # POS-musical: the singing line MIXES sustained values with sparse bursts, and the
    # sustained duration dominates -- the cantabile shape, not a busy uniform stream.
    result = _compose()
    durs: list[Fraction] = [n.duration for n in result.notes if n.voice == 0]
    assert len(set(durs)) > 1, "a cantabile line must mix note values, not one value"
    sustained, burst = _sustained_vs_burst(durs)
    assert sustained > burst, (
        f"sustained values must dominate the singing line ({sustained} vs {burst} burst)"
    )


def check_uniform_stream_fails_the_cantabile_predicate() -> None:
    # NEG-musical REJECT FIXTURE: a busy uniform 16th stream is NOT cantabile -- the
    # sustained/burst predicate the POS test relies on must reject it.
    uniform: list[Fraction] = [Fraction(1, 16)] * 16
    assert len(set(uniform)) == 1
    sustained, burst = _sustained_vs_burst(uniform)
    assert not (sustained > burst), (
        "a uniform 16th stream has no sustained substance -- the cantabile predicate "
        "must reject it, or it proves nothing"
    )


def check_arioso_plan_rejects_unknown_bar_class() -> None:
    # NEG-technical REJECT FIXTURE: the AriosoPlan validator must reject a bar class it
    # has no rhythm pattern for, at construction, before any note is made.
    AriosoPlan(bar_class=("sustain", "melisma", "sigh"), voicing_rank=0)  # accepts
    with pytest.raises(AssertionError):
        AriosoPlan(bar_class=("sustain", "waltz"), voicing_rank=0)        # rejects


def check_arioso_bar_patterns_fill_one_bar() -> None:
    for cls, pattern in _BAR_PATTERNS.items():
        total: Fraction = sum(pattern, Fraction(0))
        assert total == Fraction(1), (
            f"the {cls!r} rhythm pattern must fill a 4/4 bar (sum 1), got {total}"
        )
