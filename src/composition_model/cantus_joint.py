"""The cantus variation's JOINT between two variations (docs/Tier3_Design/partite_genre.md S12.7): where the walk
closing one variation and the other part both land on one pitch class at the next downbeat, the walk's last beat pays
for doubling the note the other part sounds into the joint -- the two would move to the octave together (Bob
2026-10-06, Scarborough bars 40-41: A4/A3 -> D4/D3). A parallel is a checker WARNING kind, so the solver PRICES the
doubled degree (`forbidden_degrees`), never filters it (operator ruling 2026-10-07): the walk doubles only where no
line avoids it.
"""
from dataclasses import replace
from fractions import Fraction

from accompany.accompany_line import AreaGrid
from theory.grid_harmony import degree_of_pc
from weave.weave_note import Placed

_PCS: int = 12


def joint_double(*, others: list[Placed], end: Fraction, close: int | None) -> int | None:
    """The pitch class the walk's last beat pays for taking: where the joint at *end* lands in octaves -- the walk's
    *close* and the other part's next note one pitch class -- the other part's note sounding into the joint. None
    where the joint does not land in octaves, or nothing follows."""
    nxt: list[int] = [p.pitch for p in others if p.onset == end]
    into: list[Placed] = [p for p in others if p.onset < end <= p.onset + p.duration]
    if close is None or not nxt or not into or (nxt[0] - close) % _PCS:  # lawcheck: L028 pitch-class comparison
        return None
    return into[-1].pitch % _PCS  # lawcheck: L028 pitch-class fold


def avoiding(*, g: AreaGrid, pc: int | None, key: str, last_beat: Fraction) -> AreaGrid:
    """*g* with pitch class *pc* (as its degree in *key*) priced on every onset from *last_beat* on."""
    if pc is None:
        return g
    degree: int = degree_of_pc(pc=pc, key=key)
    avoid: tuple[frozenset[int], ...] = g.avoid or (frozenset(),) * len(g.onsets)
    return replace(g, avoid=tuple(a | {degree} if o >= last_beat else a for o, a in zip(g.onsets, avoid)))
# Duration convention: whole-note units.
