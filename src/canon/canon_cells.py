"""The canon's motivic CELLS -- the generated subject, re-barred and rotated.

The dux's material is the SUBJECT (subject_generator, the only sanctioned source
of a subject): its (duration, degree) pairs packed into COMPLETE bars, with any
note that crosses a barline split so nothing straddles a span boundary (R016).

Bar b of the canon then sings cell `(b - 1 + cycle) % len(cells)` -- the subject's
own bars, rotated one place per canonic cycle. The rotation is what keeps the two
voices RHYTHMICALLY distinct: the comes at bar b replays bar b - distance, one
rotation behind, so the derived voice interleaves with its model instead of
marching note-against-note beside it. Pure and seed-free (A005/A008): all the
entropy is the subject's own.
"""

from fractions import Fraction

Cell = tuple[tuple[Fraction, int], ...]


def bar_cells(
    *, degrees: list[int], durations: list[Fraction], bar_length: Fraction,
) -> tuple[Cell, ...]:
    """The subject packed into complete bars of (duration, degree) pairs."""
    assert len(degrees) == len(durations) and degrees, (
        f"a subject needs one duration per degree and at least one note, got "
        f"{len(degrees)} degrees / {len(durations)} durations"
    )
    assert bar_length > 0, f"bar_length must be positive, got {bar_length}"
    cells: list[Cell] = []
    current: list[tuple[Fraction, int]] = []
    room: Fraction = bar_length
    for degree, duration in zip(degrees, durations):
        assert duration > 0, f"subject note duration must be positive, got {duration}"
        left: Fraction = duration
        while left > 0:
            take: Fraction = min(left, room)
            current.append((take, degree))
            left -= take
            room -= take
            if room > 0:
                continue
            cells.append(tuple(current))
            current, room = [], bar_length
    assert cells, (
        f"the subject is shorter than one {bar_length}-whole-note bar, so the "
        f"canon has no cell to spin; lengthen subject_length_bars"
    )
    return tuple(cells)


def cell_for_bar(*, cells: tuple[Cell, ...], bar: int, distance_bars: int) -> Cell:
    """Bar *bar*'s cell: the subject's bars rotated one place per canonic cycle."""
    assert bar >= 1, f"bar is 1-based, got {bar}"
    cycle: int = (bar - 1) // distance_bars
    return cells[((bar - 1) + cycle) % len(cells)]
