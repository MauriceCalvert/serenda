# Duration convention: whole-note units.

"""The windowed gate (spec section 8): the hard voice-leading faults a candidate's images
make against the already-placed notes they overlap, plus one bar of lookback for D013's
common-offset parallels. The authority is the checker's own gate (`weave_gate.gate_faults`,
= `check_piece` at pair-gate strictness); the window keeps the solver's forward check cheap.
Pure.
"""

from fractions import Fraction

from weave.weave_gate import Band, gate_faults
from weave.weave_note import Placed, to_notes


def window_faults(
    *, fixed: list[Placed], candidate: list[Placed], key: str, metre: tuple[int, int],
    compass: dict[int, Band], lookback: Fraction,
) -> list:
    """The hard faults `candidate` makes against every `fixed` note overlapping
    `[min(candidate onsets) - lookback, max(candidate offs))`. Empty == the candidate is
    admissible where it lands."""
    if not candidate:
        return []
    lo: Fraction = min(p.onset for p in candidate) - lookback
    hi: Fraction = max(p.off for p in candidate)
    overlapping: list[Placed] = [p for p in fixed if p.off > lo and p.onset < hi]
    return gate_faults(notes=to_notes(overlapping + candidate, key), metre=metre, compass=compass)
