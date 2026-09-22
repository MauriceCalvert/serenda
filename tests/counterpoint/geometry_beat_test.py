# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""CellGeometry.beat is the checker's beat model on the grid (W4, law_beat_octaves).

The cells it marks must be every BEAT -- every quarter of 4/4, every eighth of 3/8, every dotted
quarter of 6/8 and 12/8 -- and nothing else: a marked off-beat would make the subject law forbid
octaves the checker never pairs, a missed beat would let through a pair it faults. Authored per
metre on the default 1/16 grid, then tied to the walk the checker samples
(`theory.metre_beats.beat_onsets_in_range`), so the law and the checker read one beat model.
"""

from fractions import Fraction

from counterpoint.geometry import cell_geometry
from tests.counterpoint.support import make_frame
from theory.metre_beats import beat_onsets_in_range

# metre -> the beat cells of one bar on the 1/16 grid (authored, not derived).
_BEAT_CELLS: dict[tuple[int, int], list[int]] = {
    (4, 4): [0, 4, 8, 12],
    (3, 4): [0, 4, 8],
    (2, 4): [0, 4],
    (2, 2): [0, 8],
    (3, 8): [0, 2, 4],
    (6, 8): [0, 6],
    (12, 8): [0, 6, 12, 18],
}


def check_beat_cells_are_the_metres_beats() -> None:
    for metre, cells in _BEAT_CELLS.items():
        geom = cell_geometry(make_frame(metre=metre, n_bars=1))
        assert [c for c in range(geom.n_cells) if geom.beat[c]] == cells, f"{metre}: wrong beat cells"


def check_an_off_beat_cell_is_not_a_beat() -> None:
    """Must-reject: the eighth after a 6/8 downbeat, the sixteenth after a 4/4 beat and the quarter
    inside a 12/8 dotted beat are cells, not beats."""
    for metre, cell in (((6, 8), 2), ((4, 4), 1), ((12, 8), 4)):
        geom = cell_geometry(make_frame(metre=metre, n_bars=1))
        assert not geom.beat[cell], f"{metre}: cell {cell} ({geom.onset(cell)}) was marked a beat"


def check_beat_cells_are_the_checkers_beat_walk() -> None:
    """Over two bars, the marked onsets equal the checker's own beat walk over the span."""
    for metre in _BEAT_CELLS:
        frame = make_frame(metre=metre, n_bars=2)
        geom = cell_geometry(frame)
        marked = [geom.onset(c) for c in range(geom.n_cells) if geom.beat[c]]
        assert marked == beat_onsets_in_range(start=Fraction(0), end=frame.span_end, metre=metre), (
            f"{metre}: the grid's beats {marked} are not the checker's")
