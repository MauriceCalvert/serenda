# Degree convention: 1-based. Duration convention: whole-note units.

"""WHEN a walking line attacks, per key area (built for the trio continuo, docs/Tier3_Design/trio_continuo.md S3,
whose stage was deleted 2026-10-07; read by the partite's walks, docs/Tier3_Design/partite_genre.md).

The WALKING BASS: steady 8ths, no subject, no figure (Bach's trio bass: an 8th IOI on 46-86% of its attacks), a HARD
chord tone on every beat and the 8th between free to pass; at each harmony change it is pulled to the root.
"""
from fractions import Fraction

from common.domain import HarmonicGrid
from theory.grid_harmony import slot_at

from accompany.accompany_frame import KeyArea
from accompany.accompany_line import AreaGrid

WALK_UNIT: Fraction = Fraction(1, 8)


def _steps(*, area: KeyArea, unit: Fraction) -> tuple[tuple[Fraction, ...], tuple[Fraction, ...]]:
    """Onsets every *unit* from the area's start and their durations, the last cut at the area's end."""
    onsets: list[Fraction] = []
    t: Fraction = area.start
    while t < area.end:
        onsets.append(t)
        t += unit
    return tuple(onsets), tuple(min(unit, area.end - o) for o in onsets)


def walk_grid(*, area: KeyArea, grid: HarmonicGrid, beat: Fraction, unit: Fraction = WALK_UNIT) -> AreaGrid:
    """Steady 8ths: a hard chord tone on every beat (the walk outlines its chord, leaping where its steps cannot reach
    the next tone, Bach's "leaps at the harmony"), the 8th between free to pass; a pull to the root at each attack
    where a harmony begins. A *unit* of a beat walks in crotchets, every attack a chord tone (the cantus variation's
    bass under an ornamented tune, BWV 622's pedal); the default walks 8ths."""
    onsets, durations = _steps(area=area, unit=unit)
    changes: tuple[bool, ...] = tuple(slot_at(grid=grid, onset=o).start == o for o in onsets)
    return AreaGrid(onsets=onsets, durations=durations, pulls=changes,
                    hard=tuple(o % beat == 0 or change for o, change in zip(onsets, changes)),
                    sounds=(True,) * len(onsets))
