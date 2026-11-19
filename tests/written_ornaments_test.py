"""Written ornaments preserve the host and refuse invalid timing or spelling."""

from collections.abc import Callable
from dataclasses import replace
from fractions import Fraction as F

import pytest

from common.domain import HarmonicGrid, Note
from common.testing.dto_builders import a_grid, a_note, a_slot
from planner.compound_ornaments import appoggiatura_with_mordent, prefixed_trill, slide_with_trill
from planner.written_ornaments import (
    acciaccatura, ascending_slide, delayed_turn, long_appoggiatura,
    springer, trill_with_termination,
)


@pytest.mark.parametrize(("expand", "duration", "pitches", "lengths"), [
    (delayed_turn, F(1, 4), [76, 77, 76, 74, 76], [F(1, 8)] + [F(1, 32)] * 4),
    (trill_with_termination, F(1, 4), [77, 76, 77, 76, 77, 76, 74, 76], [F(1, 32)] * 8),
    (ascending_slide, F(1, 8), [72, 74, 76], [F(1, 32), F(1, 32), F(1, 16)]),
    (acciaccatura, F(1, 8), [77, 76], [F(1, 64), F(7, 64)]),
    (appoggiatura_with_mordent, F(1, 4), [74, 76, 74, 76], [F(1, 8), F(1, 32), F(1, 32), F(1, 16)]),
    (slide_with_trill, F(1, 4), [72, 74, 76, 77, 76, 77, 76], [F(1, 32)] * 2 + [F(1, 16)] + [F(1, 32)] * 4),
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


@pytest.mark.parametrize(("from_below", "prefix"), [
    (True, [74, 76, 77, 76]),
    (False, [77, 76, 74, 76]),
])
def check_prefixed_trill(from_below: bool, prefix: list[int]) -> None:
    host = a_note(pitch=76, onset=F(0), duration=F(1, 4), voice=0, degree=3)
    grid = a_grid(slots=(a_slot(start=F(0), end=host.duration),))
    notes = prefixed_trill(host, grid, from_below=from_below)
    assert [note.pitch for note in notes] == prefix + [77, 76, 77, 76]
    assert [note.onset for note in notes] == [F(index, 32) for index in range(8)]
    with pytest.raises(AssertionError, match="two cycles"):
        prefixed_trill(replace(host, duration=F(3, 16)), grid, from_below=from_below)


def check_springer_requires_a_contiguous_stepwise_destination() -> None:
    host = a_note(pitch=76, onset=F(0), duration=F(1, 8), voice=0, degree=3)
    destination = a_note(pitch=79, onset=F(1, 8), duration=F(1, 4), voice=0, degree=5)
    grid = a_grid(slots=(a_slot(start=F(0), end=F(1, 2)),))
    notes = springer(host, grid, destination=destination)
    assert [(n.pitch, n.onset, n.duration) for n in notes] == [
        (76, F(0), F(1, 16)), (77, F(1, 16), F(1, 16)),
    ]
    descending = springer(host, grid, destination=replace(destination, pitch=72, degree=1))
    assert [n.pitch for n in descending] == [76, 74]
    with pytest.raises(AssertionError, match="step into"):
        springer(host, grid, destination=replace(destination, pitch=77, degree=4))
    with pytest.raises(AssertionError, match="immediately"):
        springer(host, grid, destination=replace(destination, onset=F(1, 4)))
