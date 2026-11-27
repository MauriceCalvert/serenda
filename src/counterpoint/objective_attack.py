"""THE per-ATTACK melodic objective + a bass-profiled countersubject (design S11.12).

The objective fires the melodic rewards per ATTACK/MOVE and profiles the weights by voice. The
retired per-cell objective (`objective_melodic`/`objective_duet`, deleted 2026-09-03) paid
run-continuity only between ADJACENT cells, so a direction continued across a held note earned
nothing -- only a 16th-run monoculture accrued it; and it priced a re-articulated repeat and
rewarded a step for EVERY voice, so the countersubject came out a second soprano (94% stepwise)
instead of a bass. This objective fixes both:

  * CONTINUITY spans held notes -- a carry (`last_up`) tracks the direction of the most recent
    MOVE, so an 8th following an 8th in the same direction earns continuity, not only a 16th run.
  * The COUNTERSUBJECT (voice >= 1) takes a BASS profile: step and leap rewarded EQUALLY and no
    re-articulation price (corpus bass motion is 35% step / 44% leap / 20% repeat), so it can
    leap and repeat like a bass. The SUBJECT (voice 0) keeps the soprano profile. In the LIBRARY
    sweep a solved countersubject's repeats are nonetheless CAPPED -- a hard bound, not a price
    (R1, operator ruling 2026-09-29; counterpoint.law_restrike) -- so "repeat like a bass" holds
    only up to LIBRARY_LINE_RESTRIKE_MAX re-strikes there.
  * The DUET terms (contrary, suspension, per-ATTACK imperfect; dovetail dropped, fork 4) live in
    `objective_attack_duet` (M008 split).

`add_attack_objective` is the full attach (all voices + the 2-voice S+CS1 duet); `solve_layered`
reuses `attack_melodic_terms` and sums `duet_attack_terms` over its own new pairs. Hard constraints
are untouched -- the feasible set stays exactly the subject-legal set (S6 conformance verbatim); the
objective only reorders it (S2 commitment 3).
"""

from ortools.sat.python import cp_model

from counterpoint.counterpoint_spelling import POS_SCAN_HI, POS_SCAN_LO
from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.objective_attack_duet import duet_attack_terms
from counterpoint.vertical import Verticals

# Melodic weights as (soprano, bass): the subject (voice 0) prizes the step and prices a repeat;
# the countersubject (voice >= 1) steps and leaps equally and repeats free (corpus bass profile).
W_STEP: tuple[int, int] = (40, 25)          # soprano: the retired SG's stepwise weight; bass: == leap
W_LEAP: tuple[int, int] = (10, 25)          # soprano: the retired SG's leap bonus; bass: == step
W_REARTICULATION: tuple[int, int] = (25, 0)  # soprano prices a repeat; the bass may repeat freely
W_RUN_CONTINUITY: int = 40                   # same-direction continuation across a held note (#0088)
# The LIBRARY COUNTERSUBJECT's own step / leap pair and its peak (design docs/Tier3_Design/countersubject/design_cs_character.md,
# 2026-10-04). The operator, by ear: our countersubject played solo has "no melody, no rhythm"; J. S. Bach's
# countersubjects (the mined windows, first bar) step at 0.79 of their moves and peak INSIDE the line 0.86 of the time,
# ours at 0.60 and 0.52 under the bass pair above (which `objective_realised` keeps for the compose-time episodes).
W_CS_STEP: int = 35
W_CS_LEAP: int = 15
W_CS_APEX_INSIDE: int = 60                   # once per line: a note strictly above both its first and its last note
# Once per line: an ambitus wider than a third -- the subject ledger's `within_a_third` (subject_faults), which our CS2
# hit at 0.21 against J. S. Bach's countersubjects' 0.03-0.06 (scratchpad cs_ledger.py, 2026-10-04).
W_CS_WIDE: int = 60
_THIRD_STEPS: int = 2                        # an ambitus of this many diatonic steps or fewer never leaves a third


def _profile(v: int) -> int:
    """0 = soprano profile (voice 0, the subject), 1 = bass profile (the countersubject(s))."""
    return 0 if v == 0 else 1


def attack_melodic_terms(gm: GridModel, md: Melodic) -> list[cp_model.LinearExpr]:
    """The per-attack melodic terms for EVERY voice (profiled soprano vs bass), in emission order.
    Public so the layered CS2 solve can reuse the melodic half and sum its own per-pair duets."""
    terms: list[cp_model.LinearExpr] = []
    for v in range(gm.n_voices):
        terms.extend(_voice_terms(gm=gm, md=md, v=v))
    return terms


def add_attack_objective(gm: GridModel, vt: Verticals, md: Melodic,
                         extra_terms: tuple[cp_model.LinearExpr, ...] = ()) -> None:
    """Attach the per-attack maximised objective: per-voice melodic terms (profiled soprano vs
    bass) plus the 2-voice S+CS1 duet terms (contrary, suspension, per-attack imperfect; no
    dovetail)."""
    terms: list[cp_model.LinearExpr] = attack_melodic_terms(gm=gm, md=md)
    terms.extend(duet_attack_terms(gm=gm, vt=vt, md=md))
    gm.model.maximize(sum(terms) + sum(extra_terms))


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
        terms.append(md.step_into[v][c] * (W_STEP[p] if p == 0 else W_CS_STEP))
        leap: cp_model.IntVar = m.new_bool_var(f"aleap_{v}_{c}")
        m.add_bool_and([md.moved[v][c], md.step_into[v][c].negated()]).only_enforce_if(leap)
        m.add_bool_or([md.moved[v][c].negated(), md.step_into[v][c]]).only_enforce_if(leap.negated())
        terms.append(leap * (W_LEAP[p] if p == 0 else W_CS_LEAP))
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
    return terms + ([_apex_inside(gm=gm, v=v) * W_CS_APEX_INSIDE, _wider_than_a_third(gm=gm, v=v) * W_CS_WIDE]
                    if p == 1 and gm.n_cells > 2 else [])


def _wider_than_a_third(*, gm: GridModel, v: int) -> cp_model.IntVar:
    """True only if voice *v*'s ambitus (highest cell less lowest, diatonic) leaves a third."""
    m: cp_model.CpModel = gm.model
    top: cp_model.IntVar = m.new_int_var(POS_SCAN_LO, POS_SCAN_HI, f"amb_hi_{v}")
    bottom: cp_model.IntVar = m.new_int_var(POS_SCAN_LO, POS_SCAN_HI, f"amb_lo_{v}")
    m.add_max_equality(top, gm.pos[v])
    m.add_min_equality(bottom, gm.pos[v])
    wide: cp_model.IntVar = m.new_bool_var(f"amb_wide_{v}")
    m.add(top - bottom >= _THIRD_STEPS + 1).only_enforce_if(wide)
    return wide


def _apex_inside(*, gm: GridModel, v: int) -> cp_model.IntVar:
    """True only if some cell of voice *v* sounds strictly above both its first cell and its last -- a peak INSIDE the
    line (the first and last notes' own cells cannot exceed themselves)."""
    m: cp_model.CpModel = gm.model
    first, last = gm.pos[v][0], gm.pos[v][gm.n_cells - 1]
    hits: list[cp_model.IntVar] = []
    for c in range(1, gm.n_cells - 1):
        hit: cp_model.IntVar = m.new_bool_var(f"apex_{v}_{c}")
        m.add(gm.pos[v][c] >= first + 1).only_enforce_if(hit)
        m.add(gm.pos[v][c] >= last + 1).only_enforce_if(hit)
        hits.append(hit)
    inside: cp_model.IntVar = m.new_bool_var(f"apex_{v}")
    m.add_bool_or(hits).only_enforce_if(inside)
    return inside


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
