"""The line's BACKWARD PASS over cells (S4d, `docs/Tier3_Design/cello_prelude.md` section 12; S3e, S13).

S4a's backward pass ran over a window's enumerated fillings; a cell grammar offers too many to
enumerate, so this one runs over POSITIONS -- the diatonic seat of a cell's last note above its bar's
bass anchor -- with the cell's own transfer matrices as the emission. The state carries two more bits
than S4a's: which of the bar's two ANCHORS it has sounded so far, the bass it stands on and the roof it
reaches. A bar that never sounds one of them is dead, so the pass refuses such a line rather than writing
a bar whose planned bass is never heard or whose planned roof is never touched -- which is what makes the
texture compound rather than a line inside a bound (S13.1: bounded, the top leapt 0.634 of the time
against BWV 1007's 0.341).

The two anchors are counted on DIFFERENT clocks (S14): the ROOF once a bar, the FLOOR once per figure
window the clock drew. The floor bit therefore RESETS at each window, so a bar-end check for it would only
ever see the last window -- requiring both bits at the bar line contradicts the window clock outright and
kills the tail of the chain. Every bar still sounds its bass, because every bar has at least one carrying
window; the apex bars, which the clock exempts, carry their first one for exactly that reason. The bass is required once per FIGURE WINDOW that the clock drew -- 1007's half bar, 1009's
beat -- because that period is what makes it a voice rather than a low note: measured on S3e's output the
gaps between strikes inside a bar took eleven different values, where every one of Bach's pedal runs takes
exactly one. So the FLOOR bit resets at each figure window and the ROOF bit at the bar line.

Read a state as "window `w` ended on seat `k`, and the bar so far has sounded exactly the anchors in
`mask`". The weight of finishing the piece from there sums, over every seat the next cell could open on,
the family's seam onto it times the weight of every cell that leaves it. Weights are rescaled window by
window; only their ratios matter.
"""
from __future__ import annotations

import numpy as np

from composition_model.solo_line_cell_offer import CellOffer
from composition_model.solo_line_cell_weights import BOTH, FLOOR, MASKS, NEITHER, ROOF
from composition_model.solo_line_seam import SeamWeights, weight

_BAR_LINE = "bar_line"


def backward(*, offers: tuple[CellOffer, ...], seams: SeamWeights,
             struck: tuple[bool, ...] = ()) -> list[np.ndarray]:
    """Per cell, a `(seats, 4)` array: the weight of finishing the piece from each seat and mask.

    `struck[i]` says whether the figure window cell `i` ends must have sounded the bass anchor -- the
    clock's own draw. An empty `struck` asks it of every bar end only, which is S3e's behaviour."""
    assert offers, "a line needs at least one window"
    needs = struck or tuple(True for _o in offers)
    assert len(needs) == len(offers), f"{len(needs)} clock flags for {len(offers)} cells"
    out: list[np.ndarray] = [_final(offer=offers[-1])]
    for index in range(len(offers) - 2, -1, -1):
        found = _step(here=offers[index], ahead=offers[index + 1], beta=out[0], seams=seams)
        if _ends_a_figure(here=offers[index], ahead=offers[index + 1]) and needs[index]:
            for mask in MASKS:
                if not mask & FLOOR:
                    found[:, mask] = 0.0
        if _ends_a_bar(here=offers[index], ahead=offers[index + 1]):
            for mask in MASKS:
                if not mask & ROOF:
                    found[:, mask] = 0.0
        top = found.max()
        assert top > 0, (
            f"no line leaves window {index} (bar {offers[index].window.seat.bar}) for the one after it: "
            f"every cell the family offers there ends where nothing the family plays can follow, or "
            f"leaves the bar without one of its two anchors")
        out.insert(0, found / top)
    return out


def _final(*, offer: CellOffer) -> np.ndarray:
    """The last cell ends the last bar and its last figure window, so only a state that has sounded BOTH
    anchors may finish -- and it must finish ON the bar's anchor, which is the piece's final note.

    S8.13 measured that the final bar's anchor is the tonic at its lowest seat in 3 of 3 of the family
    (G2, D2, C2), and S8.5 builds the final sonority on it. Until then the line simply ran past it: seed
    1002 struck its C2 on the last beat and then left for E2, a semiquaver, mid-stride. Ending the chain
    on seat 0 is the one line that makes the piece arrive rather than stop; the roof is a bar-level bit
    and is already satisfied by an earlier cell, so nothing has to span the band in one gesture."""
    found = np.zeros((len(offer.seats), len(MASKS)))
    found[0, BOTH] = 1.0
    return found


def _step(*, here: CellOffer, ahead: CellOffer, beta: np.ndarray, seams: SeamWeights) -> np.ndarray:
    """One cell back: the seam onto every seat of the next cell, times what that cell can reach.

    A cell carrying mask `m` moves the state from `b` to `b | m`, and each bit is cleared on its own
    clock: the cell that opens a FIGURE WINDOW clears the floor bit, the cell that opens a BAR clears
    both, whatever came before (S14)."""
    kept = ~((ROOF if ahead.window.place == _BAR_LINE else 0)
             | (FLOOR if ahead.window.opens_figure else 0))
    onward = np.stack([sum(ahead.masses[m] @ beta[:, (before & kept) | m] for m in MASKS)
                       for before in MASKS], axis=1)
    return _seams(here=here, ahead=ahead, seams=seams) @ onward


def _seams(*, here: CellOffer, ahead: CellOffer, seams: SeamWeights) -> np.ndarray:
    """`S[i][j]`: the family's share of the seam from a cell ending on seat `i` to one opening on `j`."""
    return np.array([[weight(seams=seams, seam=nxt - last) for nxt in ahead.seats] for last in here.seats])


def _ends_a_bar(*, here: CellOffer, ahead: CellOffer) -> bool:
    """A cell ends its bar when the cell after it opens one."""
    assert here.window.seat.bar <= ahead.window.seat.bar, "the windows are not in bar order"
    return ahead.window.place == _BAR_LINE


def _ends_a_figure(*, here: CellOffer, ahead: CellOffer) -> bool:
    """A cell ends its figure window when the cell after it opens one -- the bass's clock (S14)."""
    return ahead.window.opens_figure
