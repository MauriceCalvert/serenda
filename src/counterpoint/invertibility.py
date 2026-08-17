"""Invertibility as selectable constraint modes (design S5/S7).

Double counterpoint at the 8ve/10th/12th, a hard-constraint MODE per interval plus a
triple mode (all three at once). Each reduces to per-vertical constraints on the home
variables -- transposition-invariant (key-free):

  * octave  -> no crossing, interval within an octave, no perfect 5th on a strong beat
               (it inverts to a dissonant 4th);
  * tenth   -> no crossing, interval within a tenth, no parallel 3rds or 6ths
               (they invert to parallel perfects);
  * twelfth -> no crossing, interval within a twelfth, no 6th on a strong beat
               (it inverts to a 7th);
  * triple  -> all three at once (the prize falls out by construction).

Running the modes stratifies the library by invertibility (design S7). The plain mode
adds none of this; "feasible = legal" holds per mode.
"""

from ortools.sat.python import cp_model

from counterpoint.frame import (
    MODE_OCTAVE, MODE_PLAIN, MODE_TENTH, MODE_TRIPLE, MODE_TWELFTH,
)
from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.vertical import Verticals

_OCTAVE: int = 12
_TENTH: int = 16   # a (major) tenth in semitones -- the register span bound
_TWELFTH: int = 19
_THIRDS: tuple[int, ...] = (3, 4)   # minor/major third interval classes
_SIXTHS: tuple[int, ...] = (8, 9)   # minor/major sixth interval classes
_FIFTH: tuple[int, ...] = (7,)


def add_invertibility(gm: GridModel, vt: Verticals, md: Melodic) -> None:
    """Apply the frame's invertibility mode. Plain mode adds nothing."""
    mode: str = gm.frame.invertibility
    if mode == MODE_PLAIN:
        return
    modes = (MODE_OCTAVE, MODE_TENTH, MODE_TWELFTH) if mode == MODE_TRIPLE else (mode,)
    for one in modes:
        _apply_one(gm=gm, vt=vt, md=md, mode=one)


def _apply_one(gm: GridModel, vt: Verticals, md: Melodic, mode: str) -> None:
    _no_crossing(gm=gm, vt=vt)
    if mode == MODE_OCTAVE:
        _bound_interval(gm=gm, vt=vt, ceiling=_OCTAVE)
        _forbid_class_on_strong(gm=gm, vt=vt, classes=_FIFTH)
    elif mode == MODE_TENTH:
        _bound_interval(gm=gm, vt=vt, ceiling=_TENTH)
        _forbid_parallel_family(gm=gm, vt=vt, md=md, family=_THIRDS, tag="p3")
        _forbid_parallel_family(gm=gm, vt=vt, md=md, family=_SIXTHS, tag="p6")
    elif mode == MODE_TWELFTH:
        _bound_interval(gm=gm, vt=vt, ceiling=_TWELFTH)
        _forbid_class_on_strong(gm=gm, vt=vt, classes=_SIXTHS)
    else:
        assert False, f"unknown invertibility sub-mode {mode!r}"


def _no_crossing(gm: GridModel, vt: Verticals) -> None:
    for c in range(gm.n_cells):
        gm.model.add(vt.crossed[c] == 0)


def _bound_interval(gm: GridModel, vt: Verticals, ceiling: int) -> None:
    for c in range(gm.n_cells):
        gm.model.add(vt.iv_abs[c] <= ceiling)


def _forbid_class_on_strong(gm: GridModel, vt: Verticals, classes: tuple[int, ...]) -> None:
    tuples = [(x,) for x in classes]
    for c in range(gm.n_cells):
        if gm.geom.strong[c]:
            gm.model.add_forbidden_assignments([vt.icls[c]], tuples)


def _forbid_parallel_family(
    gm: GridModel, vt: Verticals, md: Melodic, family: tuple[int, ...], tag: str,
) -> None:
    """No two consecutive similar-motion verticals both in *family* (parallel 3rds/6ths)."""
    m: cp_model.CpModel = gm.model
    tuples = [(x,) for x in family]
    for c in range(1, gm.n_cells):
        a = _member(m, vt.icls[c - 1], tuples, f"{tag}_a_{c}")
        b = _member(m, vt.icls[c], tuples, f"{tag}_b_{c}")
        diff_dir = m.new_bool_var(f"{tag}_dir_{c}")
        m.add(md.up[0][c] != md.up[1][c]).only_enforce_if(diff_dir)
        m.add(md.up[0][c] == md.up[1][c]).only_enforce_if(diff_dir.negated())
        m.add_bool_or([
            a.negated(), b.negated(),
            md.moved[0][c].negated(), md.moved[1][c].negated(), diff_dir,
        ])


def _member(
    m: cp_model.CpModel, var: cp_model.IntVar, tuples: list[tuple[int, ...]], name: str,
) -> cp_model.IntVar:
    b: cp_model.IntVar = m.new_bool_var(name)
    m.add_allowed_assignments([var], tuples).only_enforce_if(b)
    m.add_forbidden_assignments([var], tuples).only_enforce_if(b.negated())
    return b
