"""Per-cell vertical relationships between the two voices (design S5).

Realised-pitch verticals, computed once and shared by the parallel, dissonance,
exposed-second and crossing laws. The interval CLASS mirrors the checker detectors
exactly: `iv = abs(pitch_a - pitch_b) % 12` (piece_checker_parallels /
piece_checker_dissonance).
"""

from dataclasses import dataclass, field

from ortools.sat.python import cp_model

from common.constants import (
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_PERFECT_SEMITONE_CLASSES,
)
from counterpoint.model_grid import GridModel


@dataclass  # L022-exempt: mutable per-cell handle lists, populated in build_verticals
class Verticals:
    """Per-cell handles between voice 0 (upper) and voice 1 (lower)."""
    iv_abs: list[cp_model.IntVar] = field(default_factory=list)    # |m0-m1| (literal semitones)
    icls: list[cp_model.IntVar] = field(default_factory=list)      # |m0-m1| % 12
    consonant: list[cp_model.IntVar] = field(default_factory=list)  # Bool: icls in {0,3,4,7,8,9}
    perfect: list[cp_model.IntVar] = field(default_factory=list)    # Bool: icls in {0,7}
    crossed: list[cp_model.IntVar] = field(default_factory=list)    # Bool: m0 < m1


def build_verticals(
    gm: GridModel, off0: int = 0, off1: int = 0, tag: str = "h",
    hi: int = 0, lo: int = 1,
) -> Verticals:
    """Interval class, consonance/perfect membership, and crossing per cell, between
    (voice *hi* + off0) and (voice *lo* + off1). *hi* is the upper-sounding voice index.

    The home arrangement is (0, 0). The co-legality transforms (design S5) build a
    RE-ARRANGED vertical set on the same variables -- invertibility at N raises the CS
    by N (off1=N) so the inverted counterpoint is rechecked by the very same laws.
    Under a constant transposition the melodic vars are unchanged, so the law modules
    reuse them. The default pair (hi=0, lo=1) is the 2-voice S+CS1; the triple (design
    S8) calls this once per sounding pair {(0,1),(0,2),(1,2)}."""
    m: cp_model.CpModel = gm.model
    vt: Verticals = Verticals()
    lo0, hi0 = gm.frame.voice_ranges[hi]
    lo1, hi1 = gm.frame.voice_ranges[lo]
    span: int = (max(hi0 + off0, hi1 + off1) - min(lo0 + off0, lo1 + off1))
    cons_set = [(x,) for x in sorted(PIECE_CONSONANT_SEMITONE_CLASSES)]
    perf_set = [(x,) for x in sorted(PIECE_PERFECT_SEMITONE_CLASSES)]
    for c in range(gm.n_cells):
        m0 = _shift(gm.midi[hi][c], off0)
        m1 = _shift(gm.midi[lo][c], off1)
        _add_cell(m=m, vt=vt, m0=m0, m1=m1, span=span,
                  cons_set=cons_set, perf_set=perf_set, tag=tag, c=c)
    return vt


def _add_cell(m, vt, m0, m1, span, cons_set, perf_set, tag, c) -> None:
    """Build one cell's interval class, consonance/perfect membership, and crossing
    bool, appending each to *vt*."""
    diff = m.new_int_var(-span, span, f"vdiff_{tag}_{c}")
    m.add(diff == m0 - m1)
    iv_abs = m.new_int_var(0, span, f"vabs_{tag}_{c}")
    m.add_abs_equality(iv_abs, diff)
    icls = m.new_int_var(0, 11, f"icls_{tag}_{c}")
    m.add_modulo_equality(icls, iv_abs, 12)
    cons = _member(m, icls, cons_set, f"cons_{tag}_{c}")
    perf = _member(m, icls, perf_set, f"perf_{tag}_{c}")
    crossed = m.new_bool_var(f"cross_{tag}_{c}")
    m.add(m0 < m1).only_enforce_if(crossed)
    m.add(m0 >= m1).only_enforce_if(crossed.negated())
    vt.iv_abs.append(iv_abs)
    vt.icls.append(icls)
    vt.consonant.append(cons)
    vt.perfect.append(perf)
    vt.crossed.append(crossed)


def _member(m, var, tuples, name) -> cp_model.IntVar:
    """A reified bool: var takes one of the class values in *tuples*."""
    b: cp_model.IntVar = m.new_bool_var(name)
    m.add_allowed_assignments([var], tuples).only_enforce_if(b)
    m.add_forbidden_assignments([var], tuples).only_enforce_if(b.negated())
    return b


def _shift(var: cp_model.IntVar, off: int):
    """The variable itself when off == 0, else a linear expression var + off."""
    return var if off == 0 else var + off
