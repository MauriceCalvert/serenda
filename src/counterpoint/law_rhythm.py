# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Pin an attack pattern onto one voice's whole span (design S11.11).

A drawn countersubject rhythm (rhythm_draw) and a frozen line's own rhythm (law_freeze) become
attack constraints here. A frame parameter of the fill, never a legality law: the model's rhythm
stays free, each pin merely selects the legal rhythm this library entry carries.
"""

from fractions import Fraction

from counterpoint.model_grid import GridModel


def add_attack_pattern(gm: GridModel, v: int, durations: list[Fraction]) -> None:
    """Pin voice *v*'s attacks over the whole frame to the duration sequence. The sequence must
    end exactly at the frame's end -- a draw fills the whole budget by construction."""
    unit: Fraction = gm.geom.unit
    onsets: set[int] = set()
    pos: Fraction = Fraction(0)
    for dur in durations:
        cell: Fraction = pos / unit
        assert cell.denominator == 1, f"drawn onset {pos} is off the {unit} grid"
        onsets.add(int(cell))
        pos += dur
    end: Fraction = pos / unit
    assert end.denominator == 1 and int(end) == gm.n_cells, (
        f"drawn rhythm ends at cell {end}, frame has {gm.n_cells}; the draw must "
        f"fill the whole budget exactly"
    )
    for c in range(gm.n_cells):
        gm.model.add(gm.attack[v][c] == (1 if c in onsets else 0))
