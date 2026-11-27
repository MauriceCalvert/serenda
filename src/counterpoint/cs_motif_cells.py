"""Read recurring rhythmic cells and their transposed melodic contours."""
from collections.abc import Iterator, Sequence
from fractions import Fraction
from itertools import combinations

from theory.metre import beat_length, build_onset_list

Motif = tuple[tuple[int, ...], tuple[int, ...]]


def recurring_cells(durations: Sequence[Fraction], *, metre: tuple[int, int]) -> Iterator[Motif]:
    """Pairs of beats with the same multi-note rhythm before the shared arrival."""
    if not durations:
        return
    beat = Fraction(beat_length(metre=metre))
    starts = build_onset_list(list(durations))
    close = starts[-1]
    by_beat: dict[int, list[tuple[Fraction, int]]] = {}
    for index, onset in enumerate(starts[:-1]):
        beat_index, phase = divmod(onset, beat)
        if (beat_index + 1) * beat <= close:
            by_beat.setdefault(beat_index, []).append((phase, index))
    groups: dict[tuple[Fraction, ...], list[tuple[int, ...]]] = {}
    for entries in by_beat.values():
        if len(entries) > 1:
            groups.setdefault(tuple(p for p, _ in entries), []).append(tuple(i for _, i in entries))
    for cells in groups.values():
        yield from combinations(cells, 2)


def has_melodic_echo(*, durations: Sequence[Fraction], levels: Sequence[int],
                     metre: tuple[int, int]) -> bool:
    """True when a sounded cell returns with its rhythm and directed intervals."""
    assert len(durations) == len(levels), "countersubject pitches and durations must match"
    for first, second in recurring_cells(durations, metre=metre):
        contour = tuple(levels[i] - levels[first[0]] for i in first)
        if any(contour) and contour == tuple(levels[i] - levels[second[0]] for i in second):
            return True
    return False
