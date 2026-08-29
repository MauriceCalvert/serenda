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
  * IMPERFECT        -- the two voices a 3rd/6th/10th apart (an imperfect consonance:
                        consonant AND NOT perfect -- classes {3,4,8,9}, the 10th
                        folding onto the 3rd mod 12). This is the pitch that SOUNDS
                        THE THIRD without declaring a chord: a relationship between the
                        lines, intrinsic and transposition-invariant, so it survives
                        the piece's per-episode reharmonisation for free (unlike a slot
                        chord-third, which is meaningless against the subject's
                        disposable skeleton -- chord_not_stated stays OFF here). Bach's
                        two-part writing runs ~47% imperfect / ~30% perfect (15
                        inventions); feasibility-only solving gave us the hollow
                        inverse (~28% / ~39%). A per-cell reward tips the free vertical
                        choices toward the third; EXTRA weight at strong beats seats it
                        where the harmony registers. It stays below W_CONTRARY so
                        contrary motion still beats a wall of parallel 3rds/6ths, and
                        below the melodic step reward so it biases without buying thirds
                        at the cost of the line (S2 commitment 3: reorder, never remove
                        -- the feasible set, and thus invertibility legality and
                        certification, are untouched).
"""

from ortools.sat.python import cp_model

from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.vertical import Verticals

W_CONTRARY: int = 30    # old CONTRARY_MOTION_BONUS
W_DOVETAIL: int = 15    # old DOVETAIL_WEIGHT (operator 2026-07-20 rhythmic life)
W_SUSPENSION: int = 40  # old cs_weights.yaml suspension_individual_bonus
W_IMPERFECT: int = 15   # 3rd/6th/10th reward per cell; < W_CONTRARY (no parallel-3rd
                        # walls) and < melodic W_STEP (bias, not line damage). Doubled
                        # on strong cells (extra weight where the harmony is heard).
                        # Calibrated against Bach's ~47% imperfect (two-part inventions):
                        # a 5-seed A/B (W toggled 0<->15) lands the isolated subject solve
                        # at ~48% imperfect, up from ~28%, mostly by turning clashing
                        # passing-tones into thirds -- structural perfects are preserved.


def duet_terms(
    gm: GridModel, vt: Verticals, md: Melodic, hi: int = 0, lo: int = 1,
) -> list[cp_model.LinearExpr]:
    """The inter-voice objective terms for the *vt* pair (voices *hi*, *lo*; default the
    2-voice S+CS1 pair). A triple sums this over each sounding pair (design S8)."""
    m: cp_model.CpModel = gm.model
    tag: str = f"{hi}{lo}"
    terms: list[cp_model.LinearExpr] = []
    for c in range(1, gm.n_cells):
        diff_up: cp_model.IntVar = m.new_bool_var(f"odir_{tag}_{c}")
        m.add(md.up[hi][c] != md.up[lo][c]).only_enforce_if(diff_up)
        m.add(md.up[hi][c] == md.up[lo][c]).only_enforce_if(diff_up.negated())
        contrary: cp_model.IntVar = m.new_bool_var(f"ocontra_{tag}_{c}")
        m.add_bool_and([md.moved[hi][c], md.moved[lo][c], diff_up]).only_enforce_if(contrary)
        m.add_bool_or([
            md.moved[hi][c].negated(), md.moved[lo][c].negated(), diff_up.negated(),
        ]).only_enforce_if(contrary.negated())
        terms.append(contrary * W_CONTRARY)
        for v, other in ((hi, lo), (lo, hi)):
            dove: cp_model.IntVar = m.new_bool_var(f"odove_{tag}_{v}_{c}")
            m.add_bool_and([
                gm.attack[v][c], gm.attack[other][c].negated(),
            ]).only_enforce_if(dove)
            m.add_bool_or([
                gm.attack[v][c].negated(), gm.attack[other][c],
            ]).only_enforce_if(dove.negated())
            terms.append(dove * W_DOVETAIL)
    for c in range(gm.n_cells):
        if not gm.geom.strong[c]:
            continue
        for v in (hi, lo):
            susp: cp_model.IntVar = m.new_bool_var(f"osusp_{tag}_{v}_{c}")
            m.add_bool_and([
                gm.attack[v][c].negated(), vt.consonant[c].negated(), md.res_down[v][c],
            ]).only_enforce_if(susp)
            m.add_bool_or([
                gm.attack[v][c], vt.consonant[c], md.res_down[v][c].negated(),
            ]).only_enforce_if(susp.negated())
            terms.append(susp * W_SUSPENSION)
    terms.extend(_imperfect_terms(gm=gm, vt=vt, tag=tag))
    return terms


def _imperfect_terms(gm: GridModel, vt: Verticals, tag: str = "01") -> list[cp_model.LinearExpr]:
    """Reward each cell whose two voices form an IMPERFECT consonance -- consonant AND
    NOT perfect (a 3rd/6th/10th), the pitch that sounds the third. Per-cell base plus a
    second emission on strong cells (extra weight where the harmony registers). See the
    module docstring for why this survives per-episode reharmonisation for free."""
    m: cp_model.CpModel = gm.model
    terms: list[cp_model.LinearExpr] = []
    for c in range(gm.n_cells):
        imperf: cp_model.IntVar = m.new_bool_var(f"oimperf_{tag}_{c}")
        m.add_bool_and([
            vt.consonant[c], vt.perfect[c].negated(),
        ]).only_enforce_if(imperf)
        m.add_bool_or([
            vt.consonant[c].negated(), vt.perfect[c],
        ]).only_enforce_if(imperf.negated())
        terms.append(imperf * W_IMPERFECT)
        if gm.geom.strong[c]:
            terms.append(imperf * W_IMPERFECT)  # extra weight where the harmony is heard
    return terms
