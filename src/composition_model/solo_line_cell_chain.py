"""The line's BACKWARD PASS over cells (S4d, `docs/Tier3_Design/cello_prelude.md` section 12).

S4a's backward pass ran over a window's enumerated fillings; a cell grammar offers too many to
enumerate, so this one runs over POSITIONS -- the diatonic seat of a cell's last note above its bar's
anchor -- with the cell's own transfer matrices as the emission. The state carries one more bit than
S4a's: whether the BAR has yet sounded the anchor it stands on. A bar that never sounds it is dead, so
the pass refuses such a line rather than writing a bar whose planned bass is never heard.

Read a state as "window `w` ended on seat `k`, and the bar so far has (not) touched its anchor". The
weight of finishing the piece from there sums, over every seat the next cell could open on, the family's
seam onto it times the weight of every cell that leaves it. Weights are rescaled window by window; only
their ratios matter.
"""
from __future__ import annotations

import numpy as np

from composition_model.solo_line_cell_offer import CellOffer
from composition_model.solo_line_seam import SeamWeights, weight

_BAR_LINE = "bar_line"
UNTOUCHED, TOUCHED = 0, 1


def backward(*, offers: tuple[CellOffer, ...], seams: SeamWeights) -> list[np.ndarray]:
    """Per window, a `(seats, 2)` array: the weight of finishing the piece from each seat and bar state."""
    assert offers, "a line needs at least one window"
    out: list[np.ndarray] = [_final(offer=offers[-1])]
    for index in range(len(offers) - 2, -1, -1):
        found = _step(here=offers[index], ahead=offers[index + 1], beta=out[0], seams=seams)
        if _ends_a_bar(here=offers[index], ahead=offers[index + 1]):
            found[:, UNTOUCHED] = 0.0
        top = found.max()
        assert top > 0, (
            f"no line leaves window {index} (bar {offers[index].window.seat.bar}) for the one after it: "
            f"every cell the family offers there ends where nothing the family plays can follow")
        out.insert(0, found / top)
    return out


def _final(*, offer: CellOffer) -> np.ndarray:
    """The last window ends the last bar, so only a bar that has sounded its anchor may finish."""
    found = np.zeros((len(offer.seats), 2))
    found[:, TOUCHED] = 1.0
    return found


def _step(*, here: CellOffer, ahead: CellOffer, beta: np.ndarray, seams: SeamWeights) -> np.ndarray:
    """One window back: the seam onto every seat of the next cell, times what that cell can reach."""
    opens = ahead.window.place == _BAR_LINE
    touching = ahead.touch @ beta[:, TOUCHED]
    above_open = ahead.above @ beta[:, UNTOUCHED]
    above_held = ahead.above @ beta[:, TOUCHED]
    onward = np.stack([touching + above_open,
                       touching + (above_open if opens else above_held)], axis=1)
    return _seams(here=here, ahead=ahead, seams=seams) @ onward


def _seams(*, here: CellOffer, ahead: CellOffer, seams: SeamWeights) -> np.ndarray:
    """`S[i][j]`: the family's share of the seam from a cell ending on seat `i` to one opening on `j`."""
    return np.array([[weight(seams=seams, seam=nxt - last) for nxt in ahead.seats] for last in here.seats])


def _ends_a_bar(*, here: CellOffer, ahead: CellOffer) -> bool:
    """A window ends its bar when the window after it opens one."""
    assert here.window.seat.bar <= ahead.window.seat.bar, "the windows are not in bar order"
    return ahead.window.place == _BAR_LINE
