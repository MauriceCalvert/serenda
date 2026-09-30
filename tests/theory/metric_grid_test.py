"""The metric grid a library subject is laid on (theory.metric_grid; subject_quality_first.md addendum A1): M1 an
8th-or-longer note on the 8th grid, M2 nothing across a bar line, M3 never two consecutive beats covered. 4/4
unless stated; onsets from the downbeat, in whole notes."""
import itertools
from fractions import Fraction as F

import pytest

from theory.metric_grid import MetricState, admits, seats, state_after

_FOUR: tuple[int, int] = (4, 4)
_SIX_EIGHT: tuple[int, int] = (6, 8)


def _reference(values: tuple[F, ...], metre_beat: F, bar: F, grid: F) -> bool:
    """An independent whole-rhythm reading (the addendum simulation's `seated`): M1, M2 per note, then M3 over
    the set of covered beats."""
    onset, covered = F(0), []
    for value in values:
        if value >= grid and onset % grid:
            return False
        end = onset + value
        if (onset // bar + 1) * bar < end:
            return False
        beat = (onset // metre_beat + 1) * metre_beat
        while beat < end:
            covered.append(beat)
            beat += metre_beat
        onset = end
    return not any(b - a == metre_beat for a, b in zip(covered, covered[1:]))


def check_admits_must_reject() -> None:
    """MUST-REJECT: an 8th at 1/16; a dotted 8th at 3/16; a minim at 3/4 (it crosses the bar line); a crotchet
    at 15/16."""
    assert not admits(onset=F(1, 16), value=F(1, 8), metre=_FOUR)
    assert not admits(onset=F(3, 16), value=F(3, 16), metre=_FOUR)
    assert not admits(onset=F(3, 4), value=F(1, 2), metre=_FOUR)
    assert not admits(onset=F(7, 4), value=F(1, 2), metre=_FOUR)   # the same in bar 2 of a 2-bar frame


def check_admits_must_pass() -> None:
    """A 16th anywhere on the 16th grid; an 8th at 1/8; a crotchet off the beat on the 8th grid; a minim ending
    on the bar line."""
    assert all(admits(onset=F(k, 16), value=F(1, 16), metre=_FOUR) for k in range(32))
    assert admits(onset=F(1, 8), value=F(1, 8), metre=_FOUR)
    assert admits(onset=F(3, 8), value=F(1, 4), metre=_FOUR)
    assert admits(onset=F(1, 2), value=F(1, 2), metre=_FOUR)


def check_seats_must_reject() -> None:
    """MUST-REJECT: 8th, crotchet, crotchet, 8th leaves beats 2 and 3 covered in a row (M3); a rhythm crossing the
    bar line (M2); an 8th on an odd 16th (M1)."""
    assert not seats(values=(F(1, 8), F(1, 4), F(1, 4), F(1, 8)), metre=_FOUR)
    assert not seats(values=(F(1, 2), F(1, 4), F(1, 2)), metre=_FOUR)
    assert not seats(values=(F(1, 16), F(1, 8), F(1, 16)), metre=_FOUR)
    assert not seats(values=(F(3, 4),), metre=_FOUR)                  # beats 2 and 3 inside one note


def check_m3_needs_the_running_state() -> None:
    """A dotted 8th at 1/8, a 16th, a dotted 8th at 3/8: each note admits alone (M1 + M2), yet beats 2 and 3 are
    both covered -- only the carried state refuses it."""
    values: tuple[F, ...] = (F(1, 8), F(3, 16), F(1, 16), F(3, 16))
    onset = F(0)
    for value in values:
        assert admits(onset=onset, value=value, metre=_FOUR)
        onset += value
    assert not seats(values=values, metre=_FOUR)
    state = state_after(values=values[:3], metre=_FOUR)
    assert state.covered and not state.admits(F(3, 16)) and state.admits(F(1, 16))


def check_seats_must_pass() -> None:
    """A dotted crotchet at 0 then an 8th; 8th-crotchet-8th from 0 (one covered beat); a struck beat between
    two covered ones."""
    assert seats(values=(F(3, 8), F(1, 8)), metre=_FOUR)
    assert seats(values=(F(1, 8), F(1, 4), F(1, 8)), metre=_FOUR)
    assert seats(values=(F(1, 2), F(1, 2), F(1, 8), F(1, 4), F(1, 8), F(1, 2)), metre=_FOUR)


def check_spin_crotchets_start_on_a_beat() -> None:
    """MUST-REJECT for a hold or a crotchet lead: on_beat is false at 1/8 and 3/16, true on every beat."""
    assert not MetricState(metre=_FOUR, onset=F(1, 8)).on_beat
    assert not MetricState(metre=_FOUR, onset=F(3, 16)).on_beat
    assert all(MetricState(metre=_FOUR, onset=F(k, 4)).on_beat for k in range(8))


def check_compound_metre_reads_its_own_beats() -> None:
    """6/8: the beat is the dotted crotchet and the subdivision the 8th, so a dotted crotchet on the second beat
    seats and a crotchet across it leaves one covered beat."""
    assert seats(values=(F(3, 8), F(3, 8)), metre=_SIX_EIGHT)
    assert not admits(onset=F(1, 16), value=F(1, 8), metre=_SIX_EIGHT)
    assert not MetricState(metre=_SIX_EIGHT, onset=F(1, 4)).on_beat
    assert MetricState(metre=_SIX_EIGHT, onset=F(3, 8)).on_beat


def check_seats_agrees_with_an_independent_whole_rhythm_reading() -> None:
    """Every rhythm of up to five values from {16th, 8th, dotted 8th, crotchet, dotted crotchet, minim} in 4/4:
    `seats` equals the reference reading, and `state_after` lands where the values end."""
    alphabet: tuple[F, ...] = (F(1, 16), F(1, 8), F(3, 16), F(1, 4), F(3, 8), F(1, 2))
    kept = 0
    for n in range(1, 6):
        for values in itertools.product(alphabet, repeat=n):
            verdict = seats(values=values, metre=_FOUR)
            assert verdict == _reference(values, F(1, 4), F(1), F(1, 8)), values
            assert state_after(values=values, metre=_FOUR).onset == sum(values)
            kept += verdict
    assert 0 < kept


def check_admits_refuses_a_non_positive_value() -> None:
    """A value is positive and an onset not negative: anything else is a caller's bug, not a verdict."""
    with pytest.raises(AssertionError, match="positive"):
        admits(onset=F(0), value=F(0), metre=_FOUR)
