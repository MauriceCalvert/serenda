# Duration convention: whole-note units.

"""The solver's output (spec section 10): the solved generator lines, the per-voice seat
octaves, the placed image notes, and the search effort.

Defined here rather than in the Stage 2 solver because the Stage 1 derivation invariant
(`canon_invariant.derivation_breaches`) consumes it to re-derive each image; `canon_solver`
(Stage 2) is what populates `placed`/`nodes`. Frozen but not hashable -- it carries dicts
and lines and rides the FormalPlan, not the brief (A009).
"""

from dataclasses import dataclass

from weave.weave_line import WeaveLine
from weave.weave_note import Placed


@dataclass(frozen=True)
class CanonSolution:
    """The solved canon: generator id -> its line, voice -> seat octave, every placed image
    note (strict body only), and the search node count for the trace."""

    generators: dict[str, WeaveLine]
    seats: dict[int, int]
    placed: tuple[Placed, ...]
    nodes: int
    bass: tuple[Placed, ...] = ()
