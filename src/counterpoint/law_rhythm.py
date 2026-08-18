# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Pin a drawn attack pattern onto one voice's region (design S11.11).

The fill's rhythm draws (rhythm_draw) become attack constraints here -- the same
pin-a-selection move as law_head, applied to a voice's remaining region: the subject's
tail (behind the pinned head) or the whole countersubject. A frame parameter of the
draw, never a legality law: the model's rhythm stays free, each draw merely selects
the legal rhythm this library entry carries.
"""

from fractions import Fraction

from counterpoint.model_grid import GridModel


def add_attack_pattern(
    gm: GridModel, v: int, start_cell: int, durations: list[Fraction],
) -> None:
    """Pin voice *v*'s attacks over [start_cell, start_cell + span(durations)) to the
    drawn duration sequence. The region must end exactly at the frame's end -- the
    draws fill the remaining budget by construction."""
    unit: Fraction = gm.geom.unit
    onsets: set[int] = set()
    pos: Fraction = Fraction(start_cell) * unit
    for dur in durations:
        cell: Fraction = pos / unit
        assert cell.denominator == 1, f"drawn onset {pos} is off the {unit} grid"
        onsets.add(int(cell))
        pos += dur
    end: Fraction = pos / unit
    assert end.denominator == 1 and int(end) == gm.n_cells, (
        f"drawn rhythm ends at cell {end}, frame has {gm.n_cells}; the draw must "
        f"fill the remaining budget exactly"
    )
    for c in range(start_cell, gm.n_cells):
        gm.model.add(gm.attack[v][c] == (1 if c in onsets else 0))
