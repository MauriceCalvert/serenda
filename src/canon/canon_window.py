# Duration convention: whole-note units.

"""The windowed gate (spec section 8): the faults a candidate's images make against the
already-placed notes they overlap, plus lookback for D013's common-offset parallels. Two
authorities: the checker's pair gate (`weave_gate.gate_faults` = `check_piece` at pair-gate
strictness), and the consecutive-SIMILAR-motion limit (`canon_parallel`) the pair gate lacks
-- the counterpoint rule that stops the dux sequencing into parallel thirds/sixths at the
delay period (the bars-7-9 weakness the ear caught). The window keeps the check cheap. Pure.
"""

from fractions import Fraction

from canon.canon_parallel import longest_similar_run
from common.constants import CANON_SIMILAR_RUN_LIMIT
from weave.weave_gate import Band, gate_faults
from weave.weave_note import Placed, to_notes


def window_faults(
    *, fixed: list[Placed], candidate: list[Placed], key: str, metre: tuple[int, int],
    compass: dict[int, Band], lookback: Fraction,
) -> list:
    """The faults `candidate` makes against every `fixed` note overlapping
    `[min(candidate onsets) - lookback, max(candidate offs))`: the pair-gate hard faults, and
    any image-voice pair whose similar-motion run the candidate pushes past the limit. Empty
    == admissible."""
    if not candidate:
        return []
    lo: Fraction = min(p.onset for p in candidate) - lookback
    hi: Fraction = max(p.off for p in candidate)
    window: list[Placed] = [p for p in fixed if p.off > lo and p.onset < hi] + candidate
    faults: list = list(gate_faults(notes=to_notes(window, key), metre=metre, compass=compass))
    voices = sorted({p.voice for p in window})
    for i, va in enumerate(voices):
        for vb in voices[i + 1:]:
            if longest_similar_run(notes=window, va=va, vb=vb) > CANON_SIMILAR_RUN_LIMIT:
                faults.append(f"similar_run>{CANON_SIMILAR_RUN_LIMIT}(v{va},v{vb})")
    return faults
