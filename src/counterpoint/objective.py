"""The objective layer: rank the legal set inside the solve (design S11.9/S11.12).

The audition ruling ("random notes, walls of repeated notes") measured what
feasibility-only solving does: the legal set is almost entirely musical noise, and no
affordable post-hoc sample contains a musical line to select. The old SG was
listenable because every solve MAXIMISED an ear-tuned objective; this layer is that
lesson adapted to the fixed grid. Hard constraints are untouched -- the feasible set
stays exactly the subject-legal set (the S6 conformance suite still passes verbatim);
the objective only decides WHICH legal pairs surface.

`add_objective` is the public attach seam; it applies the per-attack objective
(`objective_attack`, ear-approved 2026-09-03 and now the sole objective -- the per-cell
path and its A/B switch are retired). It names the concept generically so callers do not
bind to the objective's internal module.
"""

from ortools.sat.python import cp_model

from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.objective_attack import add_attack_objective
from counterpoint.vertical import Verticals


def add_objective(gm: GridModel, vt: Verticals, md: Melodic,
                  extra_terms: tuple[cp_model.LinearExpr, ...] = ()) -> None:
    """Attach the maximised preference objective: the per-attack melodic terms (profiled
    soprano vs bass) plus the duet terms (contrary, suspension, per-attack imperfect)."""
    add_attack_objective(gm=gm, vt=vt, md=md, extra_terms=extra_terms)
