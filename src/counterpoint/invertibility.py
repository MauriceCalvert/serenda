"""Invertibility as selectable constraint modes (design S5/S7).

Double counterpoint at the 8ve/10th/12th, a hard-constraint MODE per interval plus a
triple mode (all three at once). Each reduces to per-vertical constraints on the home
variables -- transposition-invariant (key-free):

  * octave  -> no crossing, interval within an octave, no perfect 5th on a strong beat
               (it inverts to a dissonant 4th), no parallel perfect 4ths (they invert to
               parallel 5ths -- the certifier hears them, and the constructed line's
               envelope, cs_build_envelope, already forbids them);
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
_FOURTH: tuple[int, ...] = (5,)     # a perfect fourth: in parallel it inverts to parallel fifths


def add_invertibility(
    gm: GridModel, vt: Verticals, md: Melodic,
    hi: int = 0, lo: int = 1, mode: str | None = None, clamp_span: bool = True,
) -> None:
    """Apply an invertibility mode to the (*hi*, *lo*) pair's verticals *vt*. *mode*
    defaults to the frame's single mode (the 2-voice S+CS1 path, byte-identical); the
    triple (design S8) passes a per-pair mode -- the two new pairs (0,2)/(1,2) each at
    their own distance -- so the frozen library pair (0,1) is not re-constrained here.

    *clamp_span* is the 2-voice register clamp (interval within the distance): it holds a
    duet inside an octave/tenth/twelfth so the inversion is a literal swap. A THREE-voice
    stack's outer pair is wider than an octave, so the clamp cannot apply -- the triple
    passes clamp_span=False and relies on the class forbiddances alone, which are the
    register-invariant heart of invertibility (the certifier confirms it on realised
    pitches). Plain mode adds nothing."""
    m: str = gm.frame.invertibility if mode is None else mode
    if m == MODE_PLAIN:
        return
    modes = (MODE_OCTAVE, MODE_TENTH, MODE_TWELFTH) if m == MODE_TRIPLE else (m,)
    for one in modes:
        _apply_one(gm=gm, vt=vt, md=md, mode=one, hi=hi, lo=lo, clamp_span=clamp_span)


def _apply_one(
    gm: GridModel, vt: Verticals, md: Melodic, mode: str,
    hi: int = 0, lo: int = 1, clamp_span: bool = True,
) -> None:
    _no_crossing(gm=gm, vt=vt)
    if mode == MODE_OCTAVE:
        if clamp_span:
            _bound_interval(gm=gm, vt=vt, ceiling=_OCTAVE)
        _forbid_class_on_strong(gm=gm, vt=vt, classes=_FIFTH)
        _forbid_parallel_family(gm=gm, vt=vt, md=md, family=_FOURTH, tag="p4", hi=hi, lo=lo)
    elif mode == MODE_TENTH:
        if clamp_span:
            _bound_interval(gm=gm, vt=vt, ceiling=_TENTH)
        _forbid_parallel_family(gm=gm, vt=vt, md=md, family=_THIRDS, tag="p3", hi=hi, lo=lo)
        _forbid_parallel_family(gm=gm, vt=vt, md=md, family=_SIXTHS, tag="p6", hi=hi, lo=lo)
    elif mode == MODE_TWELFTH:
        if clamp_span:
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
    hi: int = 0, lo: int = 1,
) -> None:
    """No two consecutive similar-motion verticals of the (*hi*, *lo*) pair both in
    *family* (parallel 3rds/6ths, or 4ths). The suffix keeps the default (0, 1) pair's variable
    names unchanged so the 2-voice model is byte-identical; a new pair gets a distinct
    suffix so its variables never collide with another pair's."""
    m: cp_model.CpModel = gm.model
    suffix: str = "" if (hi, lo) == (0, 1) else f"_{hi}{lo}"
    tuples = [(x,) for x in family]
    for c in range(1, gm.n_cells):
        a = _member(m, vt.icls[c - 1], tuples, f"{tag}{suffix}_a_{c}")
        b = _member(m, vt.icls[c], tuples, f"{tag}{suffix}_b_{c}")
        diff_dir = m.new_bool_var(f"{tag}{suffix}_dir_{c}")
        m.add(md.up[hi][c] != md.up[lo][c]).only_enforce_if(diff_dir)
        m.add(md.up[hi][c] == md.up[lo][c]).only_enforce_if(diff_dir.negated())
        m.add_bool_or([
            a.negated(), b.negated(),
            md.moved[hi][c].negated(), md.moved[lo][c].negated(), diff_dir,
        ])


def _member(
    m: cp_model.CpModel, var: cp_model.IntVar, tuples: list[tuple[int, ...]], name: str,
) -> cp_model.IntVar:
    b: cp_model.IntVar = m.new_bool_var(name)
    m.add_allowed_assignments([var], tuples).only_enforce_if(b)
    m.add_forbidden_assignments([var], tuples).only_enforce_if(b.negated())
    return b
