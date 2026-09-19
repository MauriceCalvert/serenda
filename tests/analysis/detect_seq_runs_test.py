"""Falsifiable checks for the parameterised sequence-run search.

Two claims. The floor is a PARAMETER and nothing else changed: at `min_bars=3` the search
finds exactly what the DETECT pass finds, and at `min_bars=2` it also finds the two-bar runs
the pass cannot see -- which is the whole of campaign item 5. And a run is kept WHOLE, with
its step, because a flat bar list cannot tell one six-bar run from two three-bar ones and
throws away the interval W6 needs.

The fixture is an AUTHORED decorated piece, not an extract of anything (E008).
"""
from __future__ import annotations

import pytest

from analysis.device.decorated_read import DecoratedPiece, Tok
from analysis.device.detect_devices import body_bars
from analysis.device.detect_seq import SEQ_MIN_BARS, sequence_devices
from analysis.device.detect_seq_runs import flat_runs, sequence_runs


def _piece(roots: dict[int, str]) -> DecoratedPiece:
    """A decorated piece whose bars carry one harmonic root each, and one note per voice."""
    note = Tok(midi=60, deg="1", rhy_denom=4, dotted=False, chordtone=True, susp=False,
               flags="=")
    return DecoratedPiece(piece_id=1, tonic="C", mode="major", n_voices=2,
                          bars={bar: {"S": (note,), "B": (note,)} for bar in roots},
                          harm={bar: (root, root) for bar, root in roots.items()})


# Bars 1-4 descend by step (a four-bar run); bar 5 carries no readable root and breaks it;
# bars 6-7 descend by step (a TWO-bar run the pass's floor hides); bar 8 breaks it again.
_ROOTS: dict[int, str] = {1: "1", 2: "7", 3: "6", 4: "5", 5: "?", 6: "4", 7: "3", 8: "?"}


def check_a_run_is_kept_whole_with_its_step() -> None:
    piece = _piece(_ROOTS)
    runs = sequence_runs(piece, body_bars(piece), min_bars=SEQ_MIN_BARS)
    assert runs["D.sequence.down"] == [(1, 4, -1)]
    assert runs["D.sequence.up"] == []


def check_lowering_the_floor_finds_the_two_bar_run_the_pass_cannot_see() -> None:
    piece = _piece(_ROOTS)
    at_two = sequence_runs(piece, body_bars(piece), min_bars=2)["D.sequence.down"]
    at_three = sequence_runs(piece, body_bars(piece), min_bars=3)["D.sequence.down"]
    assert at_two == [(1, 4, -1), (6, 2, -1)]
    assert at_three == [(1, 4, -1)]


def check_the_detect_pass_output_is_the_expansion_of_its_runs() -> None:
    """Byte-neutrality by construction: the flat list is the run's own bars."""
    piece = _piece(_ROOTS)
    body = body_bars(piece)
    devices = sequence_devices(piece, body)
    expanded = {name: [bar for first, length, _step in runs
                       for bar in range(first, first + length)]
                for name, runs in sequence_runs(piece, body, min_bars=SEQ_MIN_BARS).items()}
    assert devices == expanded
    assert devices["D.sequence.down"] == [1, 2, 3, 4]


def check_an_ascending_run_is_named_up() -> None:
    piece = _piece({1: "1", 2: "2", 3: "3", 4: "4"})
    runs = sequence_runs(piece, body_bars(piece), min_bars=3)
    assert runs["D.sequence.up"] == [(1, 4, 1)] and runs["D.sequence.down"] == []


def check_a_descending_fifths_circle_is_named_down() -> None:
    """Root up a fourth is the folded step +3 -- the descending-fifths circle."""
    piece = _piece({1: "1", 2: "4", 3: "7", 4: "3"})
    assert sequence_runs(piece, body_bars(piece), min_bars=3)["D.sequence.down"][0][2] == 3


def check_a_bar_with_no_readable_root_breaks_the_run() -> None:
    """Five bars descending by step, with bar 3 unlabelled: two short runs, not one long."""
    piece = _piece({1: "1", 2: "7", 3: "?", 4: "5", 5: "4"})
    assert sequence_runs(piece, body_bars(piece), min_bars=2)["D.sequence.down"] == [
        (1, 2, -1), (4, 2, -1)]
    assert sequence_runs(piece, body_bars(piece), min_bars=3)["D.sequence.down"] == []


def check_flat_runs_pools_both_directions_in_bar_order() -> None:
    piece = _piece(_ROOTS)
    runs = sequence_runs(piece, body_bars(piece), min_bars=2)
    assert flat_runs(runs) == tuple(sorted(runs["D.sequence.down"] + runs["D.sequence.up"]))


def check_a_floor_below_two_is_refused() -> None:
    piece = _piece(_ROOTS)
    with pytest.raises(AssertionError) as caught:
        sequence_runs(piece, body_bars(piece), min_bars=1)
    assert "at least 2 bars" in str(caught.value)
