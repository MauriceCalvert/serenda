"""Compose the DUX -- the only line a canon composes; the comes is DERIVED.

The dux is written left to right. When its note at time t is chosen, every comes
note sounding over that note is already fixed, because the comes is the dux
`distance` bars ago: the constraint is fully known at the moment of choice, so no
backtracking is needed and no note is ever revised (D008 -- nothing is patched).
The comes is minted in the same breath as its model, by the lock and nothing
else, which is what makes the strictness a property of the construction rather
than something a later pass has to restore.

Returning None means this SUBJECT admits no canon here -- the caller redraws
(canon_draw). The line is never loosened to make a subject work (L021).
"""

from dataclasses import replace
from fractions import Fraction

from common.domain import HarmonicGrid, Note
from common.domain_canon import CanonLock
from realizer.realize_degree import degree_in_key
from theory.grid_harmony import slot_at

from canon.canon_cells import Cell, cell_for_bar
from canon.canon_gate import seat_penalty
from canon.canon_seat import (
    band_ladder,
    degree_seat,
    motive_candidates,
    sequenced_degree,
)

_DUX_VOICE: int = 0
_COMES_VOICE: int = 1
_TONIC_DEGREE: int = 1


def _place_note(
    *, onset: Fraction, duration: Fraction, degree: int, grid: HarmonicGrid,
    band: tuple[int, int], metre: tuple[int, int], dux: list[Note],
    comes: list[Note], prev: int, final: bool,
) -> Note | None:
    """The next dux note, or None when no seat in the motive's neighbourhood is
    legal against the comes. Among legal seats the one carrying fewest soft clashes
    wins, ties going to the seat truest to the motive. The FINAL note is pinned to
    the tonic: it is the canon's close, which the comes repeats a distance later."""
    slot = slot_at(grid=grid, onset=onset)
    ladder: tuple[int, ...] = band_ladder(band=band, slot=slot)
    wanted: int = (
        _TONIC_DEGREE if final else sequenced_degree(degree=degree, slot=slot)
    )
    target: int = degree_seat(
        ladder=ladder, slot=slot, degree=wanted, near=prev,
    )
    seats: list[int] = (
        [target] if final
        else motive_candidates(ladder=ladder, target=target, prev=prev)
    )
    best: Note | None = None
    best_rank: tuple[int, int, int, int] | None = None
    for pitch in seats:
        candidate: Note = Note(
            pitch=pitch, onset=onset, duration=duration, voice=_DUX_VOICE,
            degree=degree_in_key(pitch=pitch, local_key=slot.local_key),
            local_key=slot.local_key,
        )
        cost: int | None = seat_penalty(
            candidate=candidate, dux=dux, comes=comes, metre=metre,
        )
        if cost is None:
            continue
        rank: tuple[int, int, int, int] = (
            cost, abs(pitch - target), abs(pitch - prev), pitch,
        )
        if best_rank is None or rank < best_rank:
            best, best_rank = candidate, rank
    return best


def build_canon(
    *, cells: tuple[Cell, ...], grid: HarmonicGrid, lock: CanonLock,
    band: tuple[int, int], metre: tuple[int, int], bar_length: Fraction,
    total_bars: int,
) -> list[Note] | None:
    """The whole two-voice canon, or None when this subject admits none."""
    shift: Fraction = lock.distance_bars * bar_length
    last_bar: int = total_bars - lock.distance_bars
    assert last_bar >= 1, (
        f"a {total_bars}-bar canon at {lock.distance_bars} bars' distance leaves "
        f"the dux no bar to sing; lengthen the piece or shorten the distance"
    )
    dux: list[Note] = []
    comes: list[Note] = []
    prev: int = (band[0] + band[1]) // 2
    for bar in range(1, last_bar + 1):
        cell: Cell = cell_for_bar(
            cells=cells, bar=bar, distance_bars=lock.distance_bars,
        )
        onset: Fraction = (bar - 1) * bar_length
        for index, (duration, degree) in enumerate(cell):
            note: Note | None = _place_note(
                onset=onset, duration=duration, degree=degree, grid=grid,
                band=band, metre=metre, dux=dux, comes=comes, prev=prev,
                final=(bar == last_bar and index == len(cell) - 1),
            )
            if note is None:
                return None
            dux.append(note)
            comes.append(replace(
                note, onset=note.onset + shift, voice=_COMES_VOICE,
                pitch=note.pitch + lock.interval_semitones,
            ))
            prev = note.pitch
            onset += duration
    return dux + comes
