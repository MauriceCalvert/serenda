"""A soft preference for a pitch contour to return with its rhythmic cell."""
from fractions import Fraction

from ortools.sat.python import cp_model

from counterpoint.cs_motif_cells import recurring_cells
from counterpoint.model_grid import GridModel
from counterpoint.objective_attack import W_CS_STEP
from theory.metre import build_onset_list


def motif_terms(*, gm: GridModel, voice: int, durations: list[Fraction]) -> list[cp_model.LinearExpr]:
    """Give one developing idea the weight of its corresponding melodic steps."""
    if not gm.frame.develop_countersubject:
        return []
    cells = next(recurring_cells(durations, metre=gm.frame.metre), None)
    if cells is None:
        return []
    onsets = build_onset_list(durations)
    positions = gm.pos[voice]
    first, second = ([positions[int(onsets[i] / gm.geom.unit)] for i in cell] for cell in cells)
    echo = gm.model.new_bool_var(f"cs_motif_{voice}")
    moves = [gm.model.new_bool_var(f"cs_motif_{voice}_move_{i}") for i in range(1, len(first))]
    for a, b, moves_pitch in zip(first[1:], second[1:], moves, strict=True):
        gm.model.add(a - first[0] == b - second[0]).only_enforce_if(echo)
        gm.model.add(a != first[0]).only_enforce_if(moves_pitch)
    gm.model.add_bool_or(moves).only_enforce_if(echo)
    return [echo * (len(first) - 1) * W_CS_STEP]
