"""Per-voice melodic objective terms (design S11.9 repair; adapted from the old SG).

The audition proved that feasibility alone samples legal NOISE: legality defines the
set, music lives in the distribution, and the distribution is shaped here -- by
OBJECTIVE terms that rank the feasible set without removing anything from it (S2
commitment 3: reorder, never remove). Every term and weight is adapted from the old
SG's ear-tuned objective (theory.sg_constants scale: figure 100, stepwise 40,
continuity 40, contrary 30, leap 10), copied per the no-SG-import ruling.

Terms:
  * STEP reward   -- an attacked stepwise move (old STEPWISE_WEIGHT = 40).
  * LEAP reward   -- an attacked non-step move (old LEAP_BONUS = 10): movement of
                     either kind beats standing still.
  * RUN continuity -- adjacent-cell moves sharing direction (old #0088
                     continuity_weight = 40): scalar runs over jitter. On the fixed
                     grid this fires on consecutive-cell moves (the 16th runs the
                     corpus window is built around).
  * RE-ARTICULATION price -- an attack that repeats the sounding pitch. The old
                     solver HARD-banned adjacent repeats as taste (S1.1); the legality
                     model rightly admits them, so the preference layer prices them --
                     this is the term whose absence produced the "walls of repeated
                     notes" (S11.9). 25 = the old strong-beat-dissonance price scale;
                     it need not dominate because a repeat also forgoes the move
                     rewards.
"""

from ortools.sat.python import cp_model

from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel

W_STEP: int = 40            # old STEPWISE_WEIGHT (the CS solve's full value)
W_LEAP: int = 10            # old LEAP_BONUS
W_RUN_CONTINUITY: int = 40  # old #0088 continuity_weight
W_REARTICULATION: int = 25  # price; the old adjacent-repeat hard ban as a preference


def melodic_terms(gm: GridModel, md: Melodic) -> list[cp_model.LinearExpr]:
    """The per-voice objective terms for every voice, in emission order."""
    terms: list[cp_model.LinearExpr] = []
    for v in range(gm.n_voices):
        terms.extend(_voice_terms(gm=gm, md=md, v=v))
    return terms


def _voice_terms(gm: GridModel, md: Melodic, v: int) -> list[cp_model.LinearExpr]:
    m: cp_model.CpModel = gm.model
    terms: list[cp_model.LinearExpr] = []
    for c in range(1, gm.n_cells):
        terms.append(md.step_into[v][c] * W_STEP)
        leap: cp_model.IntVar = m.new_bool_var(f"oleap_{v}_{c}")
        m.add_bool_and([md.moved[v][c], md.step_into[v][c].negated()]).only_enforce_if(leap)
        m.add_bool_or([md.moved[v][c].negated(), md.step_into[v][c]]).only_enforce_if(leap.negated())
        terms.append(leap * W_LEAP)
        # A sustained cell keeps its pitch (model_grid), so moved implies attack;
        # attack & !moved is exactly a re-articulated repeat.
        reart: cp_model.IntVar = m.new_bool_var(f"oreart_{v}_{c}")
        m.add_bool_and([gm.attack[v][c], md.moved[v][c].negated()]).only_enforce_if(reart)
        m.add_bool_or([gm.attack[v][c].negated(), md.moved[v][c]]).only_enforce_if(reart.negated())
        terms.append(reart * -W_REARTICULATION)
        if c >= 2:
            same_up: cp_model.IntVar = m.new_bool_var(f"osame_{v}_{c}")
            m.add(md.up[v][c] == md.up[v][c - 1]).only_enforce_if(same_up)
            m.add(md.up[v][c] != md.up[v][c - 1]).only_enforce_if(same_up.negated())
            run: cp_model.IntVar = m.new_bool_var(f"orun_{v}_{c}")
            m.add_bool_and([md.moved[v][c - 1], md.moved[v][c], same_up]).only_enforce_if(run)
            m.add_bool_or([
                md.moved[v][c - 1].negated(), md.moved[v][c].negated(), same_up.negated(),
            ]).only_enforce_if(run.negated())
            terms.append(run * W_RUN_CONTINUITY)
    return terms
