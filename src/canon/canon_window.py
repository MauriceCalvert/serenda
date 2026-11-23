# Duration convention: whole-note units.

"""The local body gate (spec section 8): checker errors and the canon's similar-motion limit.

The canon body has no authentic cadence context. The cadence appended to it has its own gate.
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
    `[min(candidate onsets) - lookback, max(candidate offs))`: the piece-checker errors, and
    any image-voice pair whose similar-motion run the candidate pushes past the limit. Empty
    == admissible."""
    if not candidate:
        return []
    lo: Fraction = min(p.onset for p in candidate) - lookback
    hi: Fraction = max(p.off for p in candidate)
    window: list[Placed] = [p for p in fixed if p.off > lo and p.onset < hi] + candidate
    faults: list = [fault for fault in gate_faults(notes=to_notes(window, key), metre=metre, compass=compass)
                    if fault.severity == "error"]
    voices = sorted({p.voice for p in window})
    for i, va in enumerate(voices):
        for vb in voices[i + 1:]:
            if longest_similar_run(notes=window, va=va, vb=vb) > CANON_SIMILAR_RUN_LIMIT:
                faults.append(f"similar_run>{CANON_SIMILAR_RUN_LIMIT}(v{va},v{vb})")
    return faults
