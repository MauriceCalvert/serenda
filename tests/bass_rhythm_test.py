"""Reject fixtures for the figuration-bass stall detector (#0073, E007).

`emission.bass_rhythm.bass_rhythm_faults` shipped with its fixtures in tests/figuration_test.py,
which the VM excision deleted while the detector stayed in `realize_emit`. These restore the two
shapes it exists to reject -- a uniform bar and an unvaried multi-bar stretch -- the clean case it
must pass, that the voice it judges is the holder its caller names (never one it derives), that it
judges only the bars it is given, and that a bar sounding nothing but the pedal pitch is a PEDAL bar
(Bob, 2026-09-23) while a holder MOVING in one rhythmic cell is still a stall. Every threshold has a
fixture on each side of it.
"""
from fractions import Fraction

import pytest

from common.constants import (
    FIGURATION_BASS_MAX_UNVARIED_BARS,
    FIGURATION_BASS_UNIFORM_MIN_ATTACKS,
)
from common.domain import Note
from common.testing.dto_builders import a_note
from emission.bass_rhythm import bass_rhythm_faults

_BAR: Fraction = Fraction(1)          # a 4/4 bar in whole-note units
_Q: Fraction = Fraction(1, 4)
_H: Fraction = Fraction(1, 2)
_VARIED: list[Fraction] = [_H, _Q, _Q]  # three attacks, two values: never a uniform bar
_TWO: list[Fraction] = [_H, _H]         # two attacks: below the uniform threshold, still a MOVING bar
_HOLDER: int = 1                        # a soprano-led span's holder: the lower voice
_PEDAL: int = 43                        # G2, the span's pedal pitch
_MOVING: int = 48                       # C3, any pitch that is not the pedal


def _bar(*, bar: int, durations: list[Fraction], voice: int = _HOLDER, pitch: int = _MOVING) -> list[Note]:
    """One bar of *durations* in *voice*, laid end to end from its barline, every note at *pitch*."""
    notes: list[Note] = []
    onset: Fraction = (bar - 1) * _BAR
    for d in durations:
        notes.append(a_note(pitch=pitch, onset=onset, duration=d, voice=voice))
        onset += d
    return notes


def _bars(*, count: int, durations: list[Fraction], pitch: int = _MOVING) -> list[Note]:
    return [n for bar in range(1, count + 1) for n in _bar(bar=bar, durations=durations, pitch=pitch)]


def _faults(notes: list[Note], bars: int | tuple[int, ...], holder: int = _HOLDER) -> list[str]:
    judged = tuple(range(1, bars + 1)) if isinstance(bars, int) else bars
    return bass_rhythm_faults(notes=notes, bars=judged, bar_length=_BAR, holder_voice=holder, pedal_pitch=_PEDAL)


def check_a_uniform_bass_bar_is_rejected() -> None:
    """REJECT: a bar of nothing but crotchets."""
    faults = _faults(_bar(bar=1, durations=[_Q] * FIGURATION_BASS_UNIFORM_MIN_ATTACKS), 1)
    assert len(faults) == 1 and "uniform bar" in faults[0], faults


def check_a_bar_one_attack_short_of_uniform_passes() -> None:
    assert _faults(_bar(bar=1, durations=[_Q] * (FIGURATION_BASS_UNIFORM_MIN_ATTACKS - 1)), 1) == []


def check_a_varied_bar_passes() -> None:
    assert _faults(_bar(bar=1, durations=_VARIED), 1) == []


def check_an_unvaried_stretch_is_rejected() -> None:
    """REJECT: one non-uniform rhythm held for one bar more than the limit."""
    run: int = FIGURATION_BASS_MAX_UNVARIED_BARS + 1
    faults = _faults(_bars(count=run, durations=_VARIED), run)
    assert len(faults) == 1 and "unvaried stretch" in faults[0], faults


def check_a_repeat_at_the_limit_passes() -> None:
    """The boundary: exactly the permitted number of identical bars is not a stall."""
    run: int = FIGURATION_BASS_MAX_UNVARIED_BARS
    assert _faults(_bars(count=run, durations=_VARIED), run) == []


def check_two_attack_bars_are_judged() -> None:
    """REJECT: a moving bar of two attacks is judged like any other -- the pedal exemption is by PITCH,
    not by a count of attacks."""
    run: int = FIGURATION_BASS_MAX_UNVARIED_BARS + 1
    faults = _faults(_bars(count=run, durations=_TWO), run)
    assert len(faults) == 1 and "unvaried stretch" in faults[0], faults


def check_held_pedal_bars_are_not_a_stretch() -> None:
    """One pedal note held per bar, one bar past the limit, is a PEDAL (Bob 2026-09-23): the re-armed
    detector's five warnings were exactly this, a walk settled on the pedal tone. So is a pedal re-struck."""
    run: int = FIGURATION_BASS_MAX_UNVARIED_BARS + 1
    assert _faults(_bars(count=run, durations=[_BAR], pitch=_PEDAL), run) == []
    assert _faults(_bars(count=run, durations=[_Q] * FIGURATION_BASS_UNIFORM_MIN_ATTACKS, pitch=_PEDAL), run) == []


def check_a_holder_moving_in_one_long_cell_is_still_a_stall() -> None:
    """REJECT: one whole note per bar on pitches that CHANGE is a moving bass stuck in one rhythmic cell --
    the dead bass Bob hears -- so it is judged, unlike the held pedal tone."""
    run: int = FIGURATION_BASS_MAX_UNVARIED_BARS + 1
    notes = [n for bar in range(1, run + 1) for n in _bar(bar=bar, durations=[_BAR], pitch=_MOVING + bar)]
    faults = _faults(notes, run)
    assert len(faults) == 1 and "unvaried stretch" in faults[0], faults


def check_a_pedal_bar_breaks_a_stretch() -> None:
    """REJECT the stretch on either side, never across: moving bars at the limit, a pedal bar, moving bars
    at the limit again -- no fault; the same with the pedal bar made moving -- one fault over all of them."""
    limit: int = FIGURATION_BASS_MAX_UNVARIED_BARS
    count: int = 2 * limit + 1
    held: int = limit + 1
    broken = [n for bar in range(1, count + 1)
              for n in (_bar(bar=bar, durations=[_BAR], pitch=_PEDAL) if bar == held
                        else _bar(bar=bar, durations=_VARIED))]
    assert _faults(broken, count) == []
    faults = _faults(_bars(count=count, durations=_VARIED), count)
    assert len(faults) == 1 and f"for {count} bars" in faults[0], faults


def check_only_the_bars_given_are_judged() -> None:
    """The caller passes the bars whose planned holder walks (a drone bar is exempt by the plan): a uniform
    bar left out is not judged; given, it is."""
    notes = _bar(bar=1, durations=_VARIED) + _bar(bar=2, durations=[_Q] * FIGURATION_BASS_UNIFORM_MIN_ATTACKS)
    assert _faults(notes, (1,)) == []
    assert len(_faults(notes, (1, 2))) == 1


def check_bars_out_of_order_or_repeated_are_refused() -> None:
    notes = _bar(bar=1, durations=_VARIED)
    for bars in ((2, 1), (1, 1)):
        with pytest.raises(AssertionError, match="must ascend, each once"):
            _faults(notes, bars)


def check_only_the_holder_the_caller_names_is_judged() -> None:
    """The holder is the caller's (the span's rank-role walk voice, #0072), never re-derived from the lead
    (S1.0 C6): a uniform bar in voice 0 is a fault when voice 0 is named the holder and invisible when
    voice 1 is -- on a span the old derivation would have read as bass = voice 1."""
    notes = _bar(bar=1, durations=[_Q] * FIGURATION_BASS_UNIFORM_MIN_ATTACKS, voice=0)
    named = _faults(notes, 1, holder=0)
    other = _faults(notes, 1, holder=1)
    assert named and not other, (named, other)
