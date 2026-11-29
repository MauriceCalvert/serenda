"""Tests for the re-barred close's cadence gate (tools/research/bach_finals_rebar_gate; his ruling (a1), 2026-10-02).

A re-barred cut is admitted only where its bass arrives on the tonic at a position the target metre's NATIVE closes
use (at least ARRIVAL_MIN_MOVEMENTS of them), after a dominant bass. Every property ships with the case it must
REJECT: a cut arriving on a weak beat, a cut with no dominant, a position only one movement uses, and a re-barred
entry offered as a native.
"""

import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "research"))

from bach_finals_rebar_gate import (
    ARRIVAL_MIN_MOVEMENTS,
    bass_arrival,
    closes_as_bach_does,
    dominant_before_arrival,
    native_arrivals,
)

_C: int = 0


def _entry(basses: list[tuple[float, int]], metre: tuple[int, int] = (6, 8), bars: int = 2, **extra) -> dict:
    """An entry whose verticals sound one bass each (MIDI over C), a soprano a tenth above it."""
    return {"tonic_pc": _C, "metre": list(metre), "bars": bars,
            "verticals": [[onset, 0.125, [midi + 16, midi]] for onset, midi in basses], **extra}


# A 6/8 V-I arriving on the last bar's second dotted-quarter beat (0.75 + 0.375).
_BEAT_2 = _entry([(0.0, 48), (0.375, 53), (0.75, 55), (1.125, 48), (1.25, 36)])


def check_the_arrival_is_where_the_bass_reaches_the_tonic_and_stays() -> None:
    """The bass reaches C at 1.125 and stays on C (an octave drop is still the tonic) to the end; the C at 0.0 is
    not the arrival, because the bass leaves it."""
    assert bass_arrival(_BEAT_2) == Fraction(3, 8)
    assert dominant_before_arrival(_BEAT_2)


def check_a_cut_with_no_dominant_bass_is_refused() -> None:
    """REJECT: a tonic flourish, IV then I, never sounds V in the bass: it is no longer the source's cadence."""
    plagal = _entry([(0.0, 48), (0.375, 53), (0.75, 53), (1.125, 48)])
    arrivals = {(6, 8): frozenset({Fraction(3, 8)})}
    assert not dominant_before_arrival(plagal)
    assert not closes_as_bach_does(plagal, arrivals)


def check_a_cut_arriving_off_the_native_positions_is_refused() -> None:
    """REJECT: the same V-I arriving on the last bar's third eighth, where no native 6/8 close arrives."""
    weak = _entry([(0.0, 48), (0.375, 53), (0.75, 55), (1.0, 48)])
    arrivals = {(6, 8): frozenset({Fraction(0), Fraction(3, 8)})}
    assert bass_arrival(weak) == Fraction(1, 4)
    assert not closes_as_bach_does(weak, arrivals)
    assert closes_as_bach_does(_BEAT_2, arrivals)


def check_a_position_one_movement_uses_is_not_the_metre_s() -> None:
    """REJECT: native arrival positions count only when ARRIVAL_MIN_MOVEMENTS closes use them."""
    natives = [_BEAT_2] * ARRIVAL_MIN_MOVEMENTS + [_entry([(0.0, 55), (1.0, 48)])]
    assert native_arrivals(natives) == {(6, 8): frozenset({Fraction(3, 8)})}


def check_a_rebarred_entry_offered_as_a_native_is_refused() -> None:
    """REJECT: the positions are Bach's own closes'; a re-barred entry among the natives would let the gate admit
    whatever the re-barring itself produced."""
    with pytest.raises(AssertionError, match="re-barred entry"):
        native_arrivals([{**_BEAT_2, "rebarred_from": [12, 8], "bwv": "x"}])


def check_a_target_metre_with_no_native_arrival_throws() -> None:
    """A cut into a metre the natives never close in has nothing to match: refused loudly, never admitted."""
    with pytest.raises(AssertionError, match="no native close"):
        closes_as_bach_does(_entry([(0.0, 55), (0.375, 48)], metre=(3, 8)), {(6, 8): frozenset({Fraction(0)})})
