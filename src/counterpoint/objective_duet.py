"""Inter-voice (duet) objective terms (design S11.9 repair; adapted from the old SG).

The counterpoint preferences the old SG proved by ear, as objective terms on the
grid -- reorder the legal set, never remove from it (S2 commitment 3):

  * CONTRARY motion  -- both voices move, opposite directions (old
                        CONTRARY_MOTION_BONUS = 30).
  * DOVETAIL         -- one voice attacks while the other sustains (operator ruling
                        2026-07-20, countersubject_rhythm_life DOVETAIL_WEIGHT = 15):
                        the interlock that makes two voices converse.
  * SUSPENSION       -- a note held into a strong beat where it turns dissonant and
                        resolves down by step (the #0092 lean; cs_weights.yaml
                        suspension_individual_bonus = 40). The dissonance LAW already
                        licenses exactly this shape; the reward makes it sought
                        rather than merely permitted.
"""

from ortools.sat.python import cp_model

from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.vertical import Verticals

W_CONTRARY: int = 30    # old CONTRARY_MOTION_BONUS
W_DOVETAIL: int = 15    # old DOVETAIL_WEIGHT (operator 2026-07-20 rhythmic life)
W_SUSPENSION: int = 40  # old cs_weights.yaml suspension_individual_bonus


def duet_terms(gm: GridModel, vt: Verticals, md: Melodic) -> list[cp_model.LinearExpr]:
    """The two-voice objective terms, in emission order."""
    assert gm.n_voices == 2, "duet terms are 2-voice; extend for CS2 (design S8)"
    m: cp_model.CpModel = gm.model
    terms: list[cp_model.LinearExpr] = []
    for c in range(1, gm.n_cells):
        diff_up: cp_model.IntVar = m.new_bool_var(f"odir_{c}")
        m.add(md.up[0][c] != md.up[1][c]).only_enforce_if(diff_up)
        m.add(md.up[0][c] == md.up[1][c]).only_enforce_if(diff_up.negated())
        contrary: cp_model.IntVar = m.new_bool_var(f"ocontra_{c}")
        m.add_bool_and([md.moved[0][c], md.moved[1][c], diff_up]).only_enforce_if(contrary)
        m.add_bool_or([
            md.moved[0][c].negated(), md.moved[1][c].negated(), diff_up.negated(),
        ]).only_enforce_if(contrary.negated())
        terms.append(contrary * W_CONTRARY)
        for v in range(2):
            dove: cp_model.IntVar = m.new_bool_var(f"odove_{v}_{c}")
            m.add_bool_and([
                gm.attack[v][c], gm.attack[1 - v][c].negated(),
            ]).only_enforce_if(dove)
            m.add_bool_or([
                gm.attack[v][c].negated(), gm.attack[1 - v][c],
            ]).only_enforce_if(dove.negated())
            terms.append(dove * W_DOVETAIL)
    for c in range(gm.n_cells):
        if not gm.geom.strong[c]:
            continue
        for v in range(2):
            susp: cp_model.IntVar = m.new_bool_var(f"osusp_{v}_{c}")
            m.add_bool_and([
                gm.attack[v][c].negated(), vt.consonant[c].negated(), md.res_down[v][c],
            ]).only_enforce_if(susp)
            m.add_bool_or([
                gm.attack[v][c], vt.consonant[c], md.res_down[v][c].negated(),
            ]).only_enforce_if(susp.negated())
            terms.append(susp * W_SUSPENSION)
    return terms
