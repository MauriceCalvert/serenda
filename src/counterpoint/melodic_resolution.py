"""Resolution and weight recurrences per voice (design S5).

`res_down[c]` / `left_step[c]`: the note sounding at c resolves down by step / is left
by step to its successor -- read off the NEXT attack (backward recurrence). `long_note[c]`:
the note sounding at c spans >=1/8 (the weight gate) -- read off its start (forward
recurrence). Cells within one note share the same value, so a strong beat anywhere in a
note sees that note's resolution and weight.
"""

from ortools.sat.python import cp_model

from counterpoint.melodic_types import Melodic, weight_cells
from counterpoint.model_grid import GridModel


def add_resolution(gm: GridModel, md: Melodic, v: int) -> None:
    """Populate md.long_note, md.res_down, md.left_step for voice v."""
    m: cp_model.CpModel = gm.model
    n: int = gm.n_cells
    _add_long_note(gm=gm, md=md, v=v, k8=weight_cells(gm.geom.unit))
    res_down: list[cp_model.IntVar] = [m.new_bool_var(f"rdn_{v}_{c}") for c in range(n)]
    left_step: list[cp_model.IntVar] = [m.new_bool_var(f"lft_{v}_{c}") for c in range(n)]
    m.add(res_down[n - 1] == 0)   # last note has no successor to resolve into
    m.add(left_step[n - 1] == 0)
    for c in range(n - 2, -1, -1):
        nxt = gm.attack[v][c + 1]
        m.add(res_down[c] == md.down_step_into[v][c + 1]).only_enforce_if(nxt)
        m.add(res_down[c] == res_down[c + 1]).only_enforce_if(nxt.negated())
        m.add(left_step[c] == md.step_into[v][c + 1]).only_enforce_if(nxt)
        m.add(left_step[c] == left_step[c + 1]).only_enforce_if(nxt.negated())
    md.res_down.append(res_down)
    md.left_step.append(left_step)


def _add_long_note(gm: GridModel, md: Melodic, v: int, k8: int) -> None:
    m: cp_model.CpModel = gm.model
    n: int = gm.n_cells
    long_start: list[cp_model.IntVar] = []
    for s in range(n):
        ls = m.new_bool_var(f"lst_{v}_{s}")
        interior = [gm.attack[v][s + i] for i in range(1, k8) if s + i < n]
        if s + k8 - 1 > n - 1:          # note cannot reach k8 cells before the window end
            m.add(ls == 0)
        elif not interior:              # k8 == 1: every note clears 1/8
            m.add(ls == 1)
        else:                           # long iff the k8-1 cells after s all sustain
            m.add_bool_and([b.negated() for b in interior]).only_enforce_if(ls)
            m.add_bool_or(list(interior)).only_enforce_if(ls.negated())
        long_start.append(ls)
    long_note: list[cp_model.IntVar] = []
    for c in range(n):
        ln = m.new_bool_var(f"lng_{v}_{c}")
        if c == 0:
            m.add(ln == long_start[0])
        else:
            m.add(ln == long_start[c]).only_enforce_if(gm.attack[v][c])
            m.add(ln == long_note[c - 1]).only_enforce_if(gm.attack[v][c].negated())
        long_note.append(ln)
    md.long_note.append(long_note)
