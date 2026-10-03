# Degree convention: 1-based. Duration convention: whole-note units.

"""One accompanying line solved key area by key area (`accompany_frame`), each area by the shared free-line solve
(`canon.canon_free_line`) in its own key frame (docs/Tier3_Design/trio_continuo.md S3).

A producer states only what is its own -- its `Voicing` (part, register anchor, compass, which fixed lines lie under
it, root or third seats) and its `AreaGrid` builder (when it attacks, which attacks pull to a seat, which chord tones
are hard, which attacks sound) -- and this module chains the areas. The first opens on its first harmony's seat; each
closes toward the next area's first seat (the last toward *close_midi*) with a SOFT knot (`FreeLine.soft_close`: a seat
chosen without the fixed lines can force a repeat or a perfect into it, measured 2026-10-03 on 5 of 16 seeds), which
it does not sound; the next area opens, pinned, on the pitch that knot actually took, so the joins agree.
"""
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

from canon.canon_free_line import FreeGrid, FreeLine, solve_free_line
from canon.canon_free_neighbours import nearest_pos
from common.domain import HarmonicGrid
from register.skeleton import key_pos_midi
from weave.weave_note import Placed

from accompany.accompany_frame import KeyArea, false_relations, seat_at

_DEGREES_PER_OCTAVE: int = 7


@dataclass(frozen=True)
class Voicing:
    """Who the line is: its part, trace label, register anchor (MIDI), compass, the fixed parts under it, and whether
    its seats are the chord's third (the support) or its root (the walking bass)."""
    part: int
    prov: str
    anchor: int
    band: tuple[int, int]
    below: frozenset[int]
    third: bool
    common_tones: bool = False   # a repeated pitch is a held common tone (the support), never on a walking line


@dataclass(frozen=True)
class AreaGrid:
    """One area's attacks over [area.start, area.end): onsets, durations, a seat pull per onset (True: pull toward the
    seat of the harmony sounding there), a hard chord tone per onset, and whether the onset SOUNDS (False: a rest the
    line is voice-led through but never plays)."""
    onsets: tuple[Fraction, ...]
    durations: tuple[Fraction, ...]
    pulls: tuple[bool, ...]
    hard: tuple[bool, ...]
    sounds: tuple[bool, ...]


def _base0(*, key: str, anchor: int) -> int:
    """The tonic position of *key* nearest the register anchor: the line's pitch level 0 in that frame."""
    pm = key_pos_midi(key)
    return min(range(0, 12 * _DEGREES_PER_OCTAVE, _DEGREES_PER_OCTAVE), key=lambda p: (abs(pm(p) - anchor), p))


def _area(*, fixed: list[Placed], area: KeyArea, g: AreaGrid, v: Voicing, grid: HarmonicGrid,
          metre: tuple[int, int], open_midi: int, close_midi: int) -> tuple[list[Placed], int]:
    """The line over one area, its closing knot (at area.end, not sounded) dropped with its rests; and the pitch that
    knot took, where the next area opens."""
    pm = key_pos_midi(area.key)
    base0: int = _base0(key=area.key, anchor=v.anchor)

    def pl(midi: int) -> int:
        return nearest_pos(pm=pm, midi=midi) - base0

    seats: list[int | None] = [seat_at(grid=grid, onset=o, third=v.third, near=v.anchor, band=v.band) if pull
                               else None for o, pull in zip(g.onsets, g.pulls)]
    over: list[Placed] = [p for p in fixed if area.start <= p.onset + p.duration and p.onset < area.end]
    free = FreeGrid(onsets=g.onsets + (area.end,), durations=g.durations + (g.durations[-1],),
                    figures=tuple(None if m is None else pl(m) for m in seats) + (pl(close_midi),),
                    hard=g.hard + (False,),
                    avoid=tuple(false_relations(over=over, onset=o, end=o + d, key=area.key, grid=grid)
                                for o, d in zip(g.onsets, g.durations)) + (frozenset(),))
    line = FreeLine(voice=v.part, prov=v.prov, key=area.key, base0=base0, below=v.below, local_key=area.key,
                    open_pl=pl(open_midi), close_pl=pl(close_midi), soft_close=True, common_tones=v.common_tones,
                    no_loops=True)
    solved: list[Placed] = solve_free_line(fixed=fixed, free=free, line=line, grid=grid, metre=metre)
    return [p for p, sounds in zip(solved[:-1], g.sounds) if sounds], solved[-1].pitch


def solve_line(*, fixed: list[Placed], areas: tuple[KeyArea, ...], grid_of: Callable[[KeyArea], AreaGrid],
               v: Voicing, grid: HarmonicGrid, metre: tuple[int, int], close_midi: int) -> list[Placed]:
    """The accompanying line over every area, chained through the seams (module docstring)."""
    out: list[Placed] = []
    opening: int = seat_at(grid=grid, onset=areas[0].start, third=v.third, near=v.anchor, band=v.band)
    for i, area in enumerate(areas):
        g: AreaGrid = grid_of(area)
        assert g.onsets and g.onsets[0] == area.start, (
            f"{v.prov}: the key area {area.key} [{area.start}, {area.end}) opens with no attack on its first onset; "
            f"an area's line is pinned there (its opening seat)")
        nxt: int = close_midi if i == len(areas) - 1 else seat_at(
            grid=grid, onset=area.end, third=v.third, near=v.anchor, band=v.band)
        notes, opening = _area(fixed=fixed, area=area, g=g, v=v, grid=grid, metre=metre, open_midi=opening,
                               close_midi=nxt)
        out += notes
    return out
