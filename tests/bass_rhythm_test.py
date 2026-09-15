"""Reject fixtures for the figuration-bass stall detector (#0073, E007).

`emission.bass_rhythm.bass_rhythm_faults` shipped with its fixtures in tests/figuration_test.py,
which the VM excision deleted while the detector stayed live in `realize_emit`. These restore the
two shapes it exists to reject -- a uniform bar and an unvaried multi-bar stretch -- the clean case
it must pass, and the register role that decides which voice is the bass.
"""
from fractions import Fraction

from common.constants import (
    FIGURATION_BASS_MAX_UNVARIED_BARS,
    FIGURATION_BASS_UNIFORM_MIN_ATTACKS,
)
from common.domain import Note
from common.testing.dto_builders import a_figuration_spec, a_note
from emission.bass_rhythm import bass_rhythm_faults

_BAR: Fraction = Fraction(1)          # a 4/4 bar in whole-note units
_Q: Fraction = Fraction(1, 4)
_H: Fraction = Fraction(1, 2)
_VARIED: list[Fraction] = [_H, _Q, _Q]  # three attacks, two values: never a uniform bar


def _bar(*, bar: int, durations: list[Fraction], voice: int) -> list[Note]:
    """One bar of *durations* in *voice*, laid end to end from its barline."""
    notes: list[Note] = []
    onset: Fraction = (bar - 1) * _BAR
    for d in durations:
        notes.append(a_note(onset=onset, duration=d, voice=voice))
        onset += d
    return notes


def _bars(*, count: int, durations: list[Fraction], voice: int) -> list[Note]:
    return [n for bar in range(1, count + 1) for n in _bar(bar=bar, durations=durations, voice=voice)]


def check_a_uniform_bass_bar_is_rejected() -> None:
    """REJECT: a bar of nothing but crotchets (the soprano-led span's bass is voice 1)."""
    notes = _bar(bar=1, durations=[_Q] * FIGURATION_BASS_UNIFORM_MIN_ATTACKS, voice=1)
    faults = bass_rhythm_faults(notes=notes, spec=a_figuration_spec(bars=1), bar_length=_BAR)
    assert len(faults) == 1 and "uniform bar" in faults[0], faults


def check_a_varied_bar_passes() -> None:
    notes = _bar(bar=1, durations=_VARIED, voice=1)
    assert bass_rhythm_faults(notes=notes, spec=a_figuration_spec(bars=1), bar_length=_BAR) == []


def check_an_unvaried_stretch_is_rejected() -> None:
    """REJECT: one non-uniform rhythm held for one bar more than the limit."""
    run: int = FIGURATION_BASS_MAX_UNVARIED_BARS + 1
    notes = _bars(count=run, durations=_VARIED, voice=1)
    faults = bass_rhythm_faults(notes=notes, spec=a_figuration_spec(bars=run), bar_length=_BAR)
    assert len(faults) == 1 and "unvaried stretch" in faults[0], faults


def check_a_repeat_at_the_limit_passes() -> None:
    """The boundary: exactly the permitted number of identical bars is not a stall."""
    run: int = FIGURATION_BASS_MAX_UNVARIED_BARS
    notes = _bars(count=run, durations=_VARIED, voice=1)
    assert bass_rhythm_faults(notes=notes, spec=a_figuration_spec(bars=run), bar_length=_BAR) == []


def check_the_bass_follows_the_register_role() -> None:
    """A bass-led span's walk is the UPPER voice (#0072): the same uniform bar is a fault in voice 0
    there, and invisible in voice 1, which carries the figure."""
    uniform: list[Fraction] = [_Q] * FIGURATION_BASS_UNIFORM_MIN_ATTACKS
    spec = a_figuration_spec(bars=1, lead_role="bass")
    in_walk = bass_rhythm_faults(notes=_bar(bar=1, durations=uniform, voice=0), spec=spec, bar_length=_BAR)
    in_figure = bass_rhythm_faults(notes=_bar(bar=1, durations=uniform, voice=1), spec=spec, bar_length=_BAR)
    assert in_walk and not in_figure, (in_walk, in_figure)
