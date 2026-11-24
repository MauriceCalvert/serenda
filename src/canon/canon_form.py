"""Plan rhythmic departures and their strict canonic answers."""

from fractions import Fraction
from itertools import product

from common.domain import Note
from tracer import Tracer

from canon.canon_cells import Cell, cell_for_bar

# Durations in beats. A single departure takes at least two beats; shorter
# departures occur in pairs or accompany a longer one.
_PROFILES: tuple[tuple[int, ...], ...] = ((2,), (2, 1), (1, 1), (3,))


def _hold_opening(*, cell: Cell, span: Fraction) -> Cell:
    """Keep the first degree and the bar length, dropping internal attacks."""
    elapsed: Fraction = Fraction(0)
    for count, (duration, _) in enumerate(cell, start=1):
        elapsed += duration
        if elapsed < span:
            continue
        if elapsed == span and count > 1:
            return ((span, cell[0][1]),) + cell[count:]
        break
    return cell


def _placements(
    *, form: tuple[Cell, ...], span: Fraction, distance: int,
) -> dict[int, Cell]:
    """Openings which recur and have a moving partner at both entries."""
    holds: tuple[Cell, ...] = tuple(_hold_opening(cell=cell, span=span) for cell in form)
    return {
        index: holds[index]
        for index in range(distance, len(form) - distance)
        if form[index] in form[:index]
        and all(holds[partner] != form[partner]
                for partner in (index - distance, index, index + distance))
    }


def _separated(*, indices: tuple[int, ...], distance: int) -> bool:
    """Leave a bar between departures and avoid coincident answers."""
    return all(
        abs(left - right) > 1 and abs(left - right) != distance
        for position, left in enumerate(indices)
        for right in indices[position + 1:]
    )


def plan_canon_cells(
    *, cells: tuple[Cell, ...], distance_bars: int, last_bar: int, beat: Fraction,
    seed: int,
) -> tuple[Cell, ...] | None:
    """Choose a seeded profile from the ones the subject and overlap support."""
    form: tuple[Cell, ...] = tuple(
        cell_for_bar(cells=cells, bar=bar, distance_bars=distance_bars)
        for bar in range(1, last_bar + 1)
    )
    first: int = seed % len(_PROFILES)  # lawcheck: L028 seed modulo profile count produces an index
    for profile in _PROFILES[first:] + _PROFILES[:first]:
        options: list[dict[int, Cell]] = [
            _placements(form=form, span=beats * beat, distance=distance_bars)
            for beats in profile
        ]
        choices = (
            indices for indices in product(*options)
            if _separated(indices=indices, distance=distance_bars)
        )
        selected: tuple[int, ...] | None = min(
            choices, default=None,
            key=lambda indices: sum(
                abs((len(indices) + 1) * index - position * (last_bar - 1))
                for position, index in enumerate(sorted(indices), start=1)
            ),
        )
        if selected is not None:
            changes: dict[int, Cell] = {
                index: seats[index] for index, seats in zip(selected, options, strict=True)
            }
            return tuple(changes.get(index, cell) for index, cell in enumerate(form))
    return None


def trace_canon_departures(
    *, tracer: Tracer, cells: tuple[Cell, ...], form: tuple[Cell, ...],
    dux: list[Note], comes: list[Note], distance: int, bar_length: Fraction,
) -> None:
    """Trace the departures that actually seated and their locked answers."""
    openings: dict[Fraction, tuple[Note, Note]] = {
        lead.onset: (lead, answer) for lead, answer in zip(dux, comes, strict=True)
    }
    for bar, cell in enumerate(form, start=1):
        original: Cell = cell_for_bar(cells=cells, bar=bar, distance_bars=distance)
        if cell == original:
            continue
        lead, answer = openings[(bar - 1) * bar_length]
        tracer.trace_decision(
            f"L2 Canon form D022: bar {bar} beat 1 voice {lead.voice + 1} "
            f"holds MIDI {lead.pitch} for {lead.duration} whole notes "
            f"(usual opening attack lasts {original[0][0]}); "
            f"answer bar {bar + distance} beat 1 voice {answer.voice + 1} "
            f"holds MIDI {answer.pitch} for {answer.duration} whole notes"
        )
