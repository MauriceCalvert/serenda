# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Per-voice melodic-derived variables (design S5): the orchestrator.

The checker's dissonance/exposed-second treatment predicates read a note's move IN
(approached by step), its move to the successor (resolved down by step / left by
step), and its duration (the >=1/8 weight gate). On the fixed grid a note's move is
the transition at its attack cell and its resolution is the transition at the NEXT
attack; these are recovered as reified booleans the law modules consume.
"""

from counterpoint.melodic_resolution import add_resolution
from counterpoint.melodic_steps import add_steps
from counterpoint.melodic_types import Melodic, weight_cells
from counterpoint.model_grid import GridModel

__all__ = ["Melodic", "build_melodic", "weight_cells"]


def build_melodic(gm: GridModel) -> Melodic:
    """Two passes: melodic steps for every voice, then the resolution/weight
    recurrences (which read the steps of the same voice)."""
    md: Melodic = Melodic()
    for v in range(gm.n_voices):
        add_steps(gm=gm, md=md, v=v)
    for v in range(gm.n_voices):
        add_resolution(gm=gm, md=md, v=v)
    return md
