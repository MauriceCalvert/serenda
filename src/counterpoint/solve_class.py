"""The LEXICOGRAPHIC countersubject solve: the metric class minimised first, the preference objective maximised with
the class held at that minimum (M3c.2: output/nvoice_parts/m3/m3c/design_m3c.md S3, D-M3c-1; operator ruling
2026-10-02, "re-draw the duetti"). Never a weight: no ratio is tuned between the class and the preference terms.

BYTE-SAFE by construction. The plain solve (today's model and objective, untouched) runs first; where its incumbent
carries no member (`law_metric_class.class_count`), it is kept as it is. Otherwise stage A minimises the class on a
fresh copy of the same model; only where A's minimum is strictly below the plain incumbent's count does stage B solve
the preference objective under `class <= A's minimum`, hinted with A's incumbent. A stage that finds nothing keeps the
plain incumbent -- the class is priced, never a veto (`metric_parallels.md` decision 4), so the worst outcome is
today's countersubject.

*build* makes one fresh model of the draw (the same drawn rhythm and span bound every call) without an objective.
"""

from collections.abc import Callable

from ortools.sat.python import cp_model

from counterpoint.extract import SolvedPair, extract_pair
from counterpoint.law_metric_class import class_count, class_terms
from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.objective import add_objective
from counterpoint.solve_pref import max_solver
from counterpoint.vertical import Verticals

Build = Callable[[], tuple[GridModel, Verticals, Melodic]]
_FOUND: tuple[int, ...] = (cp_model.OPTIMAL, cp_model.FEASIBLE)


def _midi(gm: GridModel, solver: cp_model.CpSolver) -> list[list[int]]:
    return [[solver.value(gm.midi[v][c]) for c in range(gm.n_cells)] for v in range(gm.frame.n_voices)]


def _class_of(gm: GridModel, solver: cp_model.CpSolver) -> int:
    return class_count(midi=_midi(gm, solver), geom=gm.geom, metre=gm.frame.metre)


def solve_priced(*, build: Build, price_class: bool) -> SolvedPair | None:
    """One draw's countersubject: the plain solve, or (with *price_class*) the lexicographic one (module docstring).
    None where the plain model is infeasible (reject-on-infeasible, #0076)."""
    gm, vt, md = build()
    add_objective(gm=gm, vt=vt, md=md)
    plain = max_solver()
    if plain.solve(gm.model) not in _FOUND:
        return None
    kept: SolvedPair = extract_pair(gm=gm, value=plain.value)
    count: int = _class_of(gm, plain)
    if not price_class or count == 0:
        return kept
    gma, vta, _mda = build()
    gma.model.minimize(sum(class_terms(gma, vta)))
    least = max_solver()
    if least.solve(gma.model) not in _FOUND or _class_of(gma, least) >= count:
        return kept
    bound: int = _class_of(gma, least)
    gmb, vtb, mdb = build()
    gmb.model.add(sum(class_terms(gmb, vtb)) <= bound)
    for v in range(gmb.frame.n_voices):
        for c in range(gmb.n_cells):
            gmb.model.add_hint(gmb.midi[v][c], least.value(gma.midi[v][c]))
            gmb.model.add_hint(gmb.attack[v][c], least.value(gma.attack[v][c]))
    add_objective(gm=gmb, vt=vtb, md=mdb)
    best = max_solver()
    if best.solve(gmb.model) not in _FOUND:
        return kept
    return extract_pair(gm=gmb, value=best.value)
