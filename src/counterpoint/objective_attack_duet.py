"""Inter-voice (duet) terms of the per-attack objective (Stage I; M008 split from objective_attack).

The counterpoint preferences as objective terms, per-ATTACK where the per-cell duet was per-cell:

  * CONTRARY motion -- both voices move, opposite directions (as the per-cell duet).
  * SUSPENSION -- a note held into a strong beat where it turns dissonant and resolves down by
    step (as the per-cell duet; the dissonance law already licenses the shape).
  * IMPERFECT consonance -- a 3rd/6th/10th, rewarded only where a voice ATTACKS into it (doubled
    on strong cells), so a SUSTAINED third no longer out-earns contrary motion (report #22).
  * DOVETAIL is DROPPED (fork 4, operator ruling 2026-09-03): under the pinned production rhythm
    the attack pattern is fixed, so the dovetail booleans are constant -- they add the same amount
    to every solution and cannot move the argmax, so removing them is behaviour-neutral there.

Reorder the legal set, never remove from it (S2 commitment 3): the feasible set is untouched.
"""

from ortools.sat.python import cp_model

from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.vertical import Verticals

W_CONTRARY: int = 30
W_SUSPENSION: int = 40
W_IMPERFECT: int = 15


def duet_attack_terms(
    gm: GridModel, vt: Verticals, md: Melodic, hi: int = 0, lo: int = 1,
) -> list[cp_model.LinearExpr]:
    """Inter-voice terms for the (hi, lo) pair: contrary motion, the suspension lean, and the
    per-attack imperfect-consonance bias. No dovetail (fork 4)."""
    m: cp_model.CpModel = gm.model
    tag: str = f"{hi}{lo}"
    terms: list[cp_model.LinearExpr] = []
    for c in range(1, gm.n_cells):
        diff_up: cp_model.IntVar = m.new_bool_var(f"adir_{tag}_{c}")
        m.add(md.up[hi][c] != md.up[lo][c]).only_enforce_if(diff_up)
        m.add(md.up[hi][c] == md.up[lo][c]).only_enforce_if(diff_up.negated())
        contrary: cp_model.IntVar = m.new_bool_var(f"acontra_{tag}_{c}")
        m.add_bool_and([md.moved[hi][c], md.moved[lo][c], diff_up]).only_enforce_if(contrary)
        m.add_bool_or([
            md.moved[hi][c].negated(), md.moved[lo][c].negated(), diff_up.negated(),
        ]).only_enforce_if(contrary.negated())
        terms.append(contrary * W_CONTRARY)
    for c in range(gm.n_cells):
        if not gm.geom.strong[c]:
            continue
        for v in (hi, lo):
            susp: cp_model.IntVar = m.new_bool_var(f"asusp_{tag}_{v}_{c}")
            m.add_bool_and([
                gm.attack[v][c].negated(), vt.consonant[c].negated(), md.res_down[v][c],
            ]).only_enforce_if(susp)
            m.add_bool_or([
                gm.attack[v][c], vt.consonant[c], md.res_down[v][c].negated(),
            ]).only_enforce_if(susp.negated())
            terms.append(susp * W_SUSPENSION)
    terms.extend(_imperfect_attack_terms(gm=gm, vt=vt, hi=hi, lo=lo, tag=tag))
    return terms


def _imperfect_attack_terms(
    gm: GridModel, vt: Verticals, hi: int, lo: int, tag: str,
) -> list[cp_model.LinearExpr]:
    """Reward an imperfect consonance (consonant AND NOT perfect) only where a voice ATTACKS into
    it, doubled on strong cells -- per attack, not per sustained cell (report #22)."""
    m: cp_model.CpModel = gm.model
    terms: list[cp_model.LinearExpr] = []
    for c in range(gm.n_cells):
        imperf: cp_model.IntVar = m.new_bool_var(f"aimperf_{tag}_{c}")
        m.add_bool_and([vt.consonant[c], vt.perfect[c].negated()]).only_enforce_if(imperf)
        m.add_bool_or([vt.consonant[c].negated(), vt.perfect[c]]).only_enforce_if(imperf.negated())
        attacked: cp_model.IntVar = m.new_bool_var(f"aimpatk_{tag}_{c}")
        m.add_max_equality(attacked, [gm.attack[hi][c], gm.attack[lo][c]])
        fresh: cp_model.IntVar = m.new_bool_var(f"aimpfresh_{tag}_{c}")
        m.add_bool_and([imperf, attacked]).only_enforce_if(fresh)
        m.add_bool_or([imperf.negated(), attacked.negated()]).only_enforce_if(fresh.negated())
        terms.append(fresh * W_IMPERFECT)
        if gm.geom.strong[c]:
            terms.append(fresh * W_IMPERFECT)  # extra weight where the harmony is heard
    return terms
