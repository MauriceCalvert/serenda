"""Per-ATTACK melodic objective + a bass-profiled countersubject (design S11 repair, Stage I).

The per-cell objective (`counterpoint.objective_melodic`) pays run-continuity only between
ADJACENT cells, so a direction continued across a held note earns nothing -- only a 16th-run
monoculture accrues it. And it prices a re-articulated repeat and rewards a step for EVERY voice,
so the countersubject comes out a second soprano (94% stepwise) instead of a bass.

This module fires the melodic rewards per ATTACK/MOVE instead of per cell, and profiles the
weights by voice:

  * CONTINUITY spans held notes -- a carry (`last_up`) tracks the direction of the most recent
    MOVE, so an 8th following an 8th in the same direction earns continuity, not only a 16th run.
  * The COUNTERSUBJECT (voice >= 1) takes a BASS profile: step and leap rewarded EQUALLY and no
    re-articulation price (corpus bass motion is 35% step / 44% leap / 20% repeat), so it can
    leap and repeat like a bass. The SUBJECT (voice 0) keeps the soprano profile.
  * The DUET terms (contrary, suspension, per-ATTACK imperfect; dovetail dropped, fork 4) live in
    `objective_attack_duet` (M008 split).

Additive: selected by `objective.set_objective_mode('attack')` behind the sweep's --objective
switch; the per-cell path (`counterpoint.objective`) is the default and is untouched. Hard
constraints are unchanged -- the feasible set stays exactly the subject-legal set (S6 conformance
verbatim); the objective only reorders it (S2 commitment 3).
"""

from ortools.sat.python import cp_model

from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.objective_attack_duet import duet_attack_terms
from counterpoint.vertical import Verticals

# Melodic weights as (soprano, bass): the subject (voice 0) prizes the step and prices a repeat;
# the countersubject (voice >= 1) steps and leaps equally and repeats free (corpus bass profile).
W_STEP: tuple[int, int] = (40, 25)          # soprano: old STEPWISE_WEIGHT; bass: == leap
W_LEAP: tuple[int, int] = (10, 25)          # soprano: old LEAP_BONUS; bass: == step
W_REARTICULATION: tuple[int, int] = (25, 0)  # soprano prices a repeat; the bass may repeat freely
W_RUN_CONTINUITY: int = 40                   # same-direction continuation across a held note (#0088)


def _profile(v: int) -> int:
    """0 = soprano profile (voice 0, the subject), 1 = bass profile (the countersubject(s))."""
    return 0 if v == 0 else 1


def add_attack_objective(gm: GridModel, vt: Verticals, md: Melodic) -> None:
    """Attach the per-attack maximised objective: per-voice melodic terms (profiled soprano vs
    bass) plus the duet terms (contrary, suspension, per-attack imperfect; no dovetail)."""
    terms: list[cp_model.LinearExpr] = []
    for v in range(gm.n_voices):
        terms.extend(_voice_terms(gm=gm, md=md, v=v))
    terms.extend(duet_attack_terms(gm=gm, vt=vt, md=md))
    gm.model.maximize(sum(terms))


def _voice_terms(gm: GridModel, md: Melodic, v: int) -> list[cp_model.LinearExpr]:
    """Per-attack melodic rewards for one voice, profiled by _profile(v). step_into/leap/reart
    already fire only at an attack; the run reward is rebuilt to continue across a held note."""
    m: cp_model.CpModel = gm.model
    p: int = _profile(v)
    terms: list[cp_model.LinearExpr] = []
    # last_up[c]/ever[c]: direction of the most recent MOVE at or before c, and whether any move
    # has happened yet -- carried across held notes so continuity links ATTACKS, not cells.
    last_up: list[cp_model.IntVar] = [md.up[v][0]]
    ever: list[cp_model.IntVar] = [md.moved[v][0]]
    for c in range(1, gm.n_cells):
        terms.append(md.step_into[v][c] * W_STEP[p])
        leap: cp_model.IntVar = m.new_bool_var(f"aleap_{v}_{c}")
        m.add_bool_and([md.moved[v][c], md.step_into[v][c].negated()]).only_enforce_if(leap)
        m.add_bool_or([md.moved[v][c].negated(), md.step_into[v][c]]).only_enforce_if(leap.negated())
        terms.append(leap * W_LEAP[p])
        if W_REARTICULATION[p]:
            # attack & !moved is a re-articulated repeat; priced only under the soprano profile.
            reart: cp_model.IntVar = m.new_bool_var(f"areart_{v}_{c}")
            m.add_bool_and([gm.attack[v][c], md.moved[v][c].negated()]).only_enforce_if(reart)
            m.add_bool_or([gm.attack[v][c].negated(), md.moved[v][c]]).only_enforce_if(reart.negated())
            terms.append(reart * -W_REARTICULATION[p])
        run, cur_up, cur_ever = _run_term(m=m, md=md, v=v, c=c,
                                          last_up_prev=last_up[c - 1], ever_prev=ever[c - 1])
        terms.append(run * W_RUN_CONTINUITY)
        last_up.append(cur_up)
        ever.append(cur_ever)
    return terms


def _run_term(m: cp_model.CpModel, md: Melodic, v: int, c: int,
              last_up_prev: cp_model.IntVar, ever_prev: cp_model.IntVar
              ) -> tuple[cp_model.IntVar, cp_model.IntVar, cp_model.IntVar]:
    """The per-move continuity reward at cell c, plus the carried (last-move direction, ever-moved)
    to feed cell c+1. `run` fires iff this cell moves, a move happened before it, and its direction
    matches the most recent prior move -- so a direction sustained across a held note earns it."""
    cur_up: cp_model.IntVar = m.new_bool_var(f"alastup_{v}_{c}")
    m.add(cur_up == md.up[v][c]).only_enforce_if(md.moved[v][c])
    m.add(cur_up == last_up_prev).only_enforce_if(md.moved[v][c].negated())
    cur_ever: cp_model.IntVar = m.new_bool_var(f"aever_{v}_{c}")
    m.add_max_equality(cur_ever, [md.moved[v][c], ever_prev])
    samedir: cp_model.IntVar = m.new_bool_var(f"asame_{v}_{c}")
    m.add(md.up[v][c] == last_up_prev).only_enforce_if(samedir)
    m.add(md.up[v][c] != last_up_prev).only_enforce_if(samedir.negated())
    run: cp_model.IntVar = m.new_bool_var(f"arun_{v}_{c}")
    m.add_bool_and([md.moved[v][c], ever_prev, samedir]).only_enforce_if(run)
    m.add_bool_or([
        md.moved[v][c].negated(), ever_prev.negated(), samedir.negated(),
    ]).only_enforce_if(run.negated())
    return run, cur_up, cur_ever
