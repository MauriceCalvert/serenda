# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walk's FIGURES (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.3 W3) and its cadential ARRIVAL.

``figures_for``: half bar *k*'s connector figures, Bach's own for its (root motion, seat interval) first, then the
pooled order (``weave_walk_idiom``), the first ``FIGURES_TRIED`` of them: all 84 figures Bach wrote twice or more and
the first singletons (177 pooled) -- the width the ear-approved prototype searched (S8.13.14).
``arrives``: the walk's last quaver reaches the aim by step or by a fourth or fifth (a preference, S8.13.18).
"""
from weave.weave_walk_frame import Frame
from weave.weave_walk_idiom import Figure, figure_order

FIGURES_TRIED: int = 120
_STEP_MAX: int = 2
_CADENTIAL: frozenset[int] = frozenset({5, 7})   # the last quaver approaches the aim by step or a fourth or fifth


def figures_for(fr: Frame, k: int, interval: int) -> list[Figure]:
    """Half bar *k*'s figures toward a seat *interval* steps away (module docstring)."""
    motion: int = (fr.slots[k + 1].root_pc - fr.slots[k].root_pc) % 12 if k + 1 < len(fr.slots) else 0  # lawcheck: L028 a root motion, a pitch-class interval
    return figure_order(fr.idiom, motion, interval)[:FIGURES_TRIED]


def arrives(move: int) -> bool:
    """The walk's last quaver reaches the aim by step or by a fourth or fifth (a cadential bass)."""
    return move != 0 and (move <= _STEP_MAX or move in _CADENTIAL)
