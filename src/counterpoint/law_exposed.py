"""exposed_second as a realised-grid hard constraint (design S4).

`_check_exposed_seconds`: a WEAK-beat literal adjacent second (|pitch_a - pitch_b| in
{1,2}, so compound ninths are excluded -- literal, not class), >=1/8 weight, where a
voice is leap-isolated (it attacks here and is neither approached by step nor left by
step). Hard for a subject (the whole-piece "warning" tiering does not apply). Neither
voice may be leap-isolated on such a second.

Shares the pedal-exemption caveat of law_dissonance (not modelled; set-equality scoped
around it, design S6).
"""

from ortools.sat.python import cp_model

from common.constants import PIECE_STEP_MAX_SEMITONES
from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.vertical import Verticals


def add_exposed_second(
    gm: GridModel, vt: Verticals, md: Melodic, hi: int = 0, lo: int = 1,
) -> None:
    """No leap-isolated weak-beat literal second on the *vt* pair (voices *hi*, *lo*;
    default the 2-voice S+CS1 pair)."""
    m: cp_model.CpModel = gm.model
    step: int = PIECE_STEP_MAX_SEMITONES
    tag: str = f"{hi}{lo}"
    for c in range(gm.n_cells):
        if gm.geom.strong[c]:
            continue                      # weak beats only (complement of the dissonance law)
        second = m.new_bool_var(f"lit2_{tag}_{c}")   # literal adjacent second: 1 <= |m0-m1| <= 2
        second_tuples = [(x,) for x in range(1, step + 1)]
        m.add_allowed_assignments([vt.iv_abs[c]], second_tuples).only_enforce_if(second)
        m.add_forbidden_assignments([vt.iv_abs[c]], second_tuples).only_enforce_if(second.negated())
        for v in (hi, lo):
            isolated = _leap_isolated(m, md, gm.attack[v][c], v, c, tag=tag)
            # forbid: literal second, both notes >=1/8, and this voice leap-isolated.
            m.add_bool_or([
                second.negated(),
                md.long_note[hi][c].negated(),
                md.long_note[lo][c].negated(),
                isolated.negated(),
            ])


def _leap_isolated(
    m: cp_model.CpModel, md: Melodic, attack: cp_model.IntVar, v: int, c: int, tag: str = "",
) -> cp_model.IntVar:
    """A bool == (voice v attacks at c AND is neither approached by step nor left by
    step) -- the checker's _voice_leap_isolated. A sustained note is never isolated."""
    b: cp_model.IntVar = m.new_bool_var(f"iso_{tag}_{v}_{c}")
    m.add_bool_and([
        attack, md.step_into[v][c].negated(), md.left_step[v][c].negated(),
    ]).only_enforce_if(b)
    m.add_bool_or([
        attack.negated(), md.step_into[v][c], md.left_step[v][c],
    ]).only_enforce_if(b.negated())
    return b
