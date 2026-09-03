"""The objective layer: rank the legal set inside the solve (design S11.9 repair).

The audition ruling ("random notes, walls of repeated notes") measured what
feasibility-only solving does: the legal set is almost entirely musical noise, and no
affordable post-hoc sample contains a musical line to select. The old SG was
listenable because every solve MAXIMISED an ear-tuned objective; this module is that
lesson adapted to the fixed grid. Hard constraints are untouched -- the feasible set
stays exactly the subject-legal set (the S6 conformance suite still passes verbatim);
the objective only decides WHICH legal pairs surface.
"""

import os

from ortools.sat.python import cp_model

from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.objective_duet import duet_terms
from counterpoint.objective_melodic import melodic_terms
from counterpoint.vertical import Verticals

# Stage-I A/B switch: 'cell' (default -- the per-cell objective below) or 'attack'
# (counterpoint.objective_attack, per-attack + bass-profiled CS). Carried in an ENVIRONMENT
# variable, not a module global, because the DCP sweep solves in fresh worker PROCESSES
# (subject_dcp_pool's ProcessPoolExecutor recycles a worker per unit): a spawned worker inherits
# the parent env, so the CLI sets the var once before the pool starts and every worker reads it.
# The default keeps every caller and the conformance suite on the per-cell path until the ear
# approves the per-attack objective (then the cell path is deleted in its own commit).
_OBJECTIVE_ENV: str = "SG_OBJECTIVE_MODE"


def objective_mode() -> str:
    """The active objective mode from the environment ('cell' default). Read per solve so a worker
    process picks up the CLI's choice through the inherited environment."""
    mode: str = os.environ.get(_OBJECTIVE_ENV, "cell")
    assert mode in ("cell", "attack"), (
        f"{_OBJECTIVE_ENV} must be 'cell' or 'attack', got {mode!r}")
    return mode


def set_objective_mode(mode: str) -> None:
    """Select which objective the solve maximises, for this process AND its future worker children
    (it sets the inherited environment variable). The sweep CLI calls this once before solving."""
    assert mode in ("cell", "attack"), f"objective mode must be 'cell' or 'attack', got {mode!r}"
    os.environ[_OBJECTIVE_ENV] = mode


def add_objective(gm: GridModel, vt: Verticals, md: Melodic) -> None:
    """Attach the maximised preference objective to the model. In 'cell' mode (default): per-voice
    melodic terms (step/leap/run rewards, the re-articulation price) plus the duet terms (contrary
    motion, dovetail, suspension). In 'attack' mode: the per-attack objective (Stage I)."""
    if objective_mode() == "attack":
        from counterpoint.objective_attack import add_attack_objective
        add_attack_objective(gm=gm, vt=vt, md=md)
        return
    terms: list[cp_model.LinearExpr] = melodic_terms(gm=gm, md=md)
    terms.extend(duet_terms(gm=gm, vt=vt, md=md))
    gm.model.maximize(sum(terms))
