"""The METRIC CLASS as a PRICE on the frozen-subject countersubject fill (M3c.2: output/nvoice_parts/m3/m3c/design_m3c.md
S3; the class ruling `docs/Tier4_Specs/metric_parallels.md` question 5, 2026-09-28: priced, never vetoed).

The class (`checker.piece_checker_beat_octaves.is_metric_parallel_pair`, the one home of its predicate) pairs two grid
verticals one beat, or one first subdivision, apart: both voices change pitch CLASS and the two verticals share one
perfect class -- a fifth in similar motion, or an octave/unison in similar or contrary motion. In the fill, voice 0 is
the FROZEN subject and voice 1 its countersubject below it, so a grid pair is a member exactly when the subject's pitch
class changes and the vertical keeps one interval class that is an octave (any motion: the countersubject's class then
changes too) or a fifth in similar motion. The pair is counted in the octave-INVERTED arrangement as well (the
countersubject lifted above, the seat a formation's side gives it, which M3c.1's `pair_class_count` reads): a home
FOURTH there is a fifth. The tenth and twelfth arrangements are not modelled; M3c.1's exact count still makes the
library's final choice among the drawn countersubjects.

`class_terms` puts one bool per grid pair on a model, forced true wherever the pair is a member (a LOWER bound: a
minimised or upper-bounded sum makes it exact); `class_count` is its mirror on solved MIDI, so the lexicographic solve
(`counterpoint.solve_class`) prices a plain solve's incumbent without adding a variable to that model.
"""

from ortools.sat.python import cp_model

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from counterpoint.geometry import CellGeometry
from counterpoint.model_grid import GridModel
from counterpoint.vertical import Verticals
from theory.metre import beat_length
from theory.metre_beats import subdivision_length

_OCTAVE_CLASS: int = 0
# A fifth in the home arrangement, and a fourth -- the fifth of the octave-inverted one.
_FIFTH_CLASSES: tuple[int, ...] = (7, 5)
# Keeps a difference of two MIDI pitches non-negative before the modulo (CP-SAT's modulo wants a sign-safe operand).
_MIDI_SPAN: int = 128


def grid_pairs(*, geom: CellGeometry, metre: tuple[int, int]) -> list[tuple[int, int]]:
    """Every pair of consecutive grid cells of the beat grid and of the first-subdivision grid, in cell order."""
    out: set[tuple[int, int]] = set()
    for step in (beat_length(metre=metre), subdivision_length(metre=metre)):
        assert (step / geom.unit).denominator == 1, (
            f"the grid unit {geom.unit} does not divide the class's grid step {step}: the class cannot be read on "
            f"cells -- a frame's unit must divide its beat's first subdivision")
        points: list[int] = [c for c in range(geom.n_cells) if geom.onset(c) % step == 0]
        out.update(zip(points, points[1:]))
    return sorted(out)


def is_member(*, a1: int, b1: int, a2: int, b2: int) -> bool:
    """One grid pair of the frozen subject (a) over its countersubject (b), home or octave-inverted (module docstring)."""
    if a1 % PIECE_OCTAVE_SEMITONES == a2 % PIECE_OCTAVE_SEMITONES:  # lawcheck: L028 a pitch-class identity
        return False
    i1: int = abs(a1 - b1) % PIECE_OCTAVE_SEMITONES  # lawcheck: L028 an interval class
    if i1 != abs(a2 - b2) % PIECE_OCTAVE_SEMITONES:  # lawcheck: L028 an interval class
        return False
    return i1 == _OCTAVE_CLASS or (i1 in _FIFTH_CLASSES and (a2 > a1) == (b2 > b1))


def class_count(*, midi: list[list[int]], geom: CellGeometry, metre: tuple[int, int]) -> int:
    """The members a solved pair (*midi*[v][c], voice 0 the subject) carries over the grid pairs."""
    return sum(is_member(a1=midi[0][p], b1=midi[1][p], a2=midi[0][c], b2=midi[1][c])
               for p, c in grid_pairs(geom=geom, metre=metre))


def _reified(m: cp_model.CpModel, expr: cp_model.LinearExpr | cp_model.BoundedLinearExpression, name: str,
             negation: cp_model.BoundedLinearExpression) -> cp_model.IntVar:
    """A bool true exactly when the linear constraint *expr* holds (*negation* its complement)."""
    b: cp_model.IntVar = m.new_bool_var(name)
    m.add(expr).only_enforce_if(b)
    m.add(negation).only_enforce_if(b.negated())
    return b


def class_terms(gm: GridModel, vt: Verticals) -> list[cp_model.IntVar]:
    """One bool per grid pair of the S+CS1 pair, forced true where the pair is a member (module docstring)."""
    m: cp_model.CpModel = gm.model
    out: list[cp_model.IntVar] = []
    for p, c in grid_pairs(geom=gm.geom, metre=gm.frame.metre):
        tag: str = f"{p}_{c}"
        rest: cp_model.IntVar = m.new_int_var(0, PIECE_OCTAVE_SEMITONES - 1, f"mc_r_{tag}")
        m.add_modulo_equality(rest, gm.midi[0][c] - gm.midi[0][p] + _MIDI_SPAN, PIECE_OCTAVE_SEMITONES)
        moved: cp_model.IntVar = _reified(m, rest != 0, f"mc_mv_{tag}", rest == 0)
        same: cp_model.IntVar = _reified(m, vt.icls[p] == vt.icls[c], f"mc_eq_{tag}", vt.icls[p] != vt.icls[c])
        ups: list[cp_model.IntVar] = [_reified(m, gm.midi[v][c] > gm.midi[v][p], f"mc_up{v}_{tag}",
                                               gm.midi[v][c] <= gm.midi[v][p]) for v in (0, 1)]
        member: cp_model.IntVar = m.new_bool_var(f"mc_{tag}")
        octave = _reified(m, vt.icls[p] == _OCTAVE_CLASS, f"mc_o_{tag}", vt.icls[p] != _OCTAVE_CLASS)
        m.add_bool_or([moved.negated(), same.negated(), octave.negated(), member])
        for k in _FIFTH_CLASSES:
            fifth = _reified(m, vt.icls[p] == k, f"mc_f{k}_{tag}", vt.icls[p] != k)
            for up0, up1 in ((ups[0], ups[1]), (ups[0].negated(), ups[1].negated())):
                m.add_bool_or([moved.negated(), same.negated(), fifth.negated(), up0.negated(), up1.negated(), member])
        out.append(member)
    return out
