# Duration convention: whole-note units.

"""PREPARED TIES for a syncopated walking line (docs/Tier3_Design/partite_genre.md S11.2): a note tied over a beat
must be a tone of that beat's chord too, never a clash struck by the tune over it (Bob 2026-10-05: "C#3 still
sounding when the tune arrives on D4", bar 20). Given to the solver as further degrees the note pays for taking
(`AreaGrid.avoid`): a tied clash is a checker WARNING kind off a cadence, so it is PRICED, never filtered (operator
ruling 2026-10-07), and sounds only where no line avoids it.
"""
from dataclasses import replace
from fractions import Fraction

from accompany.accompany_line import AreaGrid
from common.domain import HarmonicGrid, HarmonicSlot
from theory.grid_harmony import natural_scale_pcs, slot_at

_PCS: int = 12


def _sounding(*, slot: HarmonicSlot, degree: int) -> int:
    """The pitch class the line sounds *degree* at in *slot*: its natural, raised where the slot declares it."""
    natural: int = natural_scale_pcs(key=slot.local_key)[degree - 1]
    return (natural + 1) % _PCS if natural in slot.raised_natural_pcs else natural  # lawcheck: L028 pitch-class wrap


def _off_chord(slot: HarmonicSlot) -> frozenset[int]:
    return frozenset(d for d in range(1, 8) if _sounding(slot=slot, degree=d) not in slot.chord_pcs)


def prepared_ties(*, g: AreaGrid, grid: HarmonicGrid, beat: Fraction) -> AreaGrid:
    """*g* with each note tied over a beat held to that beat's chord as well."""
    avoid: list[frozenset[int]] = []
    for onset, duration in zip(g.onsets, g.durations):
        tied: list[Fraction] = [beat * k for k in range(int(onset // beat) + 1, int((onset + duration) // beat) + 1)  # lawcheck: L028 beat index to its onset
                                if onset < beat * k < onset + duration]
        avoid.append(_off_chord(slot_at(grid=grid, onset=tied[0])) if tied else frozenset())
    return replace(g, avoid=tuple(avoid))
