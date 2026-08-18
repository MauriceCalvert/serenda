"""Solve / enumerate / rank the legal set (design S6/S7/S11.9).

`enumerate_pairs` walks the feasible set via a solution callback (num_workers=1, which
CP-SAT requires for enumerate_all_solutions) -- the exact-set walk the soundness and
set-equality conformance tests need. `solve_one` is a single feasibility check for the
completeness fixtures. The preference solves live in the sibling `solve_pref` (M008
split) and are re-exported here: `solve_best` (the free-rhythm objective front, the
diagnostic probe) and `solve_drawn` (the production fill: corpus-mix rhythm draws
pinned per draw, pitches solved under the objective). The offline library-fill
(library.py) parallelises across FRAMES and MODES rather than across workers of one
solve.
"""

from ortools.sat.python import cp_model

from counterpoint.extract import SolvedPair, extract_pair
from counterpoint.frame import SolveFrame
from counterpoint.laws import build_legal_model
from counterpoint.model_grid import GridModel
from counterpoint.solve_pref import solve_best, solve_drawn

__all__ = [
    "enumerate_model", "enumerate_pairs", "is_feasible", "solve_best",
    "solve_drawn", "solve_one",
]


class _Collector(cp_model.CpSolverSolutionCallback):
    """Collects each solution as a SolvedPair, up to *limit*."""

    def __init__(self, gm: GridModel, limit: int) -> None:
        super().__init__()
        self._gm = gm
        self._limit = limit
        self.pairs: list[SolvedPair] = []

    def on_solution_callback(self) -> None:
        self.pairs.append(extract_pair(gm=self._gm, value=self.value))
        if len(self.pairs) >= self._limit:
            self.stop_search()


def enumerate_model(gm: GridModel, limit: int) -> list[SolvedPair]:
    """Every solution of an already-built model, up to *limit*. The conformance
    differential test builds the model, adds its bounding restrictions, then calls this."""
    solver = cp_model.CpSolver()
    solver.parameters.enumerate_all_solutions = True
    solver.parameters.num_workers = 1
    collector = _Collector(gm=gm, limit=limit)
    solver.solve(gm.model, collector)
    return collector.pairs


def enumerate_pairs(frame: SolveFrame, limit: int) -> list[SolvedPair]:
    """Every legal pair for the frame, up to *limit* (the walk terminates early at the
    cap). Deterministic: a single worker enumerating all solutions."""
    gm, _vt, _md = build_legal_model(frame=frame)
    return enumerate_model(gm=gm, limit=limit)


def is_feasible(frame: SolveFrame) -> bool:
    """True iff the frame admits any legal pair -- the completeness/illegality oracle."""
    gm, _vt, _md = build_legal_model(frame=frame)
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    status = solver.solve(gm.model)
    return status in (cp_model.OPTIMAL, cp_model.FEASIBLE)


def solve_one(frame: SolveFrame) -> SolvedPair | None:
    """One legal pair for the frame, or None if infeasible."""
    gm, _vt, _md = build_legal_model(frame=frame)
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    status = solver.solve(gm.model)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None
    return extract_pair(gm=gm, value=solver.value)
