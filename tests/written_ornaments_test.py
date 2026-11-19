"""Written ornaments preserve the host and refuse invalid timing or spelling."""

from collections.abc import Callable
from dataclasses import replace
from fractions import Fraction as F

import pytest

from common.domain import HarmonicGrid, Note
from common.testing.dto_builders import a_grid, a_note, a_slot
from planner.written_ornaments import acciaccatura, ascending_slide, delayed_turn, long_appoggiatura, trill_with_termination


@pytest.mark.parametrize(("expand", "duration", "pitches", "lengths"), [
    (delayed_turn, F(1, 4), [76, 77, 76, 74, 76], [F(1, 8)] + [F(1, 32)] * 4),
    (trill_with_termination, F(1, 4), [77, 76, 77, 76, 77, 76, 74, 76], [F(1, 32)] * 8),
    (ascending_slide, F(1, 8), [72, 74, 76], [F(1, 32), F(1, 32), F(1, 16)]),
    (acciaccatura, F(1, 8), [77, 76], [F(1, 64), F(7, 64)]),
])
def check_written_figure(expand: Callable[[Note, HarmonicGrid], list[Note]], duration: F,
                         pitches: list[int], lengths: list[F]) -> None:
    host = a_note(pitch=76, onset=F(1, 8), duration=duration, voice=1, degree=3)
    grid = a_grid(slots=(a_slot(start=F(0), end=host.onset + host.duration),))
    notes = expand(host, grid)
    assert [n.pitch for n in notes] == pitches
    assert [n.duration for n in notes] == lengths
    assert notes[0].onset == host.onset and notes[-1].onset + notes[-1].duration == host.onset + host.duration
    assert all(a.onset + a.duration == b.onset for a, b in zip(notes, notes[1:]))
    assert all(n.voice == host.voice and n.ornament is None and n.local_key == "C" for n in notes)
    with pytest.raises(AssertionError, match="unsigned"):
        expand(replace(host, ornament="turn"), grid)
    with pytest.raises(AssertionError, match="fit one harmonic slot"):
        expand(host, a_grid(slots=(a_slot(start=F(0), end=F(1, 4)),)) if duration > F(1, 8)
               else a_grid(slots=(a_slot(start=F(0), end=F(3, 16)),)))


def check_termination_refuses_a_host_that_can_only_hold_a_turn() -> None:
    host = a_note(pitch=76, onset=F(0), duration=F(1, 8), voice=0, degree=3)
    with pytest.raises(AssertionError, match="four attacks"):
        trill_with_termination(host, a_grid(slots=(a_slot(start=F(0), end=F(1, 8)),)))


def check_delayed_turn_refuses_attacks_finer_than_the_engraving_grid() -> None:
    host = a_note(pitch=76, onset=F(0), duration=F(1, 16), voice=0, degree=3)
    with pytest.raises(AssertionError, match="four attacks"):
        delayed_turn(host, a_grid(slots=(a_slot(start=F(0), end=F(1, 16)),)))

@pytest.mark.parametrize(("from_below", "duration", "lean", "pitch"), [
    (False, F(1, 4), F(1, 8), 77),
    (True, F(1, 4), F(1, 8), 74),
    (False, F(3, 8), F(1, 4), 77),
    (True, F(3, 8), F(1, 4), 74),
])
def check_long_appoggiatura_uses_direction_and_host_value(
    from_below: bool, duration: F, lean: F, pitch: int,
) -> None:
    host = a_note(pitch=76, onset=F(0), duration=duration, voice=0, degree=3)
    grid = a_grid(slots=(a_slot(start=F(0), end=duration),))
    ornament = long_appoggiatura(host, grid, from_below=from_below)
    assert [(n.pitch, n.onset, n.duration) for n in ornament] == [
        (pitch, F(0), lean), (76, lean, duration - lean),
    ]
