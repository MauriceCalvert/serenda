"""parallel_perfect as a realised-grid hard constraint (design S4).

`find_pair_parallels`: two consecutive common-offset verticals both a perfect class
{0,7}, the SAME class, both voices moving in the same direction. On the fixed grid the
common-offset walk reduces to comparing consecutive cells: a sustaining voice has
delta 0 and self-exempts (the rule needs both voices to move), so cell-to-cell
comparison reproduces the detector's attack-offset comparison byte-for-byte
(design S5). Forbidden everywhere in the subject.
"""

from ortools.sat.python import cp_model

from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.vertical import Verticals


def add_parallel_perfect(
    gm: GridModel, vt: Verticals, md: Melodic, hi: int = 0, lo: int = 1,
) -> None:
    """No two consecutive verticals form a realised parallel perfect fifth/octave, on
    the *vt* pair (voices *hi*, *lo*; default the 2-voice S+CS1 pair)."""
    m: cp_model.CpModel = gm.model
    for c in range(1, gm.n_cells):
        eqcls = m.new_bool_var(f"eqcls_{hi}{lo}_{c}")
        m.add(vt.icls[c] == vt.icls[c - 1]).only_enforce_if(eqcls)
        m.add(vt.icls[c] != vt.icls[c - 1]).only_enforce_if(eqcls.negated())
        diff_dir = m.new_bool_var(f"pdir_{hi}{lo}_{c}")   # the two voices moved in opposite directions
        m.add(md.up[hi][c] != md.up[lo][c]).only_enforce_if(diff_dir)
        m.add(md.up[hi][c] == md.up[lo][c]).only_enforce_if(diff_dir.negated())
        # A parallel needs: both verticals perfect, same class, both voices moved,
        # same direction. Forbid that conjunction by asserting its negation as a clause.
        m.add_bool_or([
            vt.perfect[c - 1].negated(),
            vt.perfect[c].negated(),
            eqcls.negated(),
            md.moved[hi][c].negated(),
            md.moved[lo][c].negated(),
            diff_dir,
        ])
