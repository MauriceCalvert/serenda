"""plan_metre: a movement's metre is the one in force at its NOTATED ORIGIN (dcml_programme.md S3).

The measured defect (2026-10-08): 14 preferred movements carried no metre and 4 a wrong header
metre because the metre was read at the window's start, BEFORE the origin -- where a file states
only a numerator-1 anacrusis marker, or a sequencer's default 4/4 ahead of an empty first bar,
while the music's real signature starts AT the origin (`music_origin` skips the empty bar).
Falsifiers first (E007): each case below must flip under the defect; the genuine short pickup
must NOT gain a metre, because placing its origin a pickup before tick 0 would breach the
non-negative origin invariant -- that case is deferred, and this fixture pins the deferral.
"""
from __future__ import annotations

from corpus.tools.canonical.midi_load.load_rows import TimeSigRow
from corpus.tools.canonical.plan_metre import plan_metre

_PPQ = 480
_WHOLE = 4 * _PPQ


def _sig(seq: int, at_tick: int, num: int, den: int) -> TimeSigRow:
    return TimeSigRow(number=0, seq=seq, at_tick=at_tick, num=num, den=den)


def _plan(sigs: tuple[TimeSigRow, ...], first_onset: int):
    return plan_metre(time_sigs=sigs, key_sigs=(), tick_lo=0, tick_hi=20 * _WHOLE, ppq=_PPQ,
                      first_onset=first_onset, from_catalogue=None)


def check_empty_anacrusis_bar_takes_the_metre_at_the_origin() -> None:
    plan = _plan((_sig(0, 0, 1, 4), _sig(1, _PPQ, 3, 4)), first_onset=_PPQ)
    assert (plan.time_num, plan.time_den, plan.authority) == (3, 4, "midi")
    assert plan.origin_tick == _PPQ and plan.changes == ()


def check_default_metre_before_an_empty_first_bar_yields_to_the_real_one() -> None:
    plan = _plan((_sig(0, 0, 4, 4), _sig(1, _WHOLE, 3, 4)), first_onset=_WHOLE)
    assert (plan.time_num, plan.time_den) == (3, 4)
    assert plan.origin_tick == _WHOLE and plan.changes == ()


def check_a_movement_whose_metre_starts_at_its_first_note_is_unchanged() -> None:
    plan = _plan((_sig(0, 0, 3, 4), _sig(1, 4 * 3 * _PPQ, 2, 4)), first_onset=0)
    assert (plan.time_num, plan.time_den, plan.origin_tick) == (3, 4, 0)
    assert plan.changes == ((4 * 3 * _PPQ, 2, 4),)


def check_a_genuine_short_pickup_stays_withheld() -> None:
    plan = _plan((_sig(0, 0, 1, 4), _sig(1, _PPQ, 3, 4)), first_onset=0)
    assert (plan.time_num, plan.authority, plan.origin_tick) == (None, "none", 0)
