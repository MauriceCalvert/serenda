"""The line's BACKWARD PASS over cells (S4d, `docs/Tier3_Design/cello_prelude.md` section 12; S3e, S13).

S4a's backward pass ran over a window's enumerated fillings; a cell grammar offers too many to
enumerate, so this one runs over POSITIONS -- the diatonic seat of a cell's last note above its bar's
bass anchor -- with the cell's own transfer matrices as the emission. The state carries two more bits
than S4a's: which of the window's two ANCHORS it has sounded so far, the bass it stands on and the roof
it reaches. A window that never sounds one of them is dead, so the pass refuses such a line rather than
writing one whose planned bass is never heard or whose planned roof is never touched -- which is what
makes the texture compound rather than a line inside a bound (S13.1: bounded, the top leapt 0.634 of the
time against BWV 1007's 0.341).

BOTH anchors are counted on the FIGURE WINDOW's clock (S19; at S14 the roof was counted once a BAR). The
floor is required once per figure window the clock drew -- 1007's half bar, 1009's beat -- because that
period is what makes it a voice rather than a low note: measured on S3e's output the gaps between strikes
inside a bar took eleven different values, where every one of Bach's pedal runs takes exactly one. The
roof is required once per figure window because that is the grain at which the soprano's pitch CHANGES:
Bach strikes a top in 82 of BWV 1007's 84 windows and in all 254 of BWV 1009's, and a window's top IS its
highest note by construction. Asking it once a BAR instead asked one cell in two or three to climb to a
roof seated from the BAR's gap -- nine or ten diatonic seats, that gap being the max over the bar's
windows -- and that is the hole S18.1 names: one line forced to touch two anchor pitches with nothing
guaranteeing it can. A bar line opens a figure window too, so this subsumes the bar-end check rather than
dropping it.

Read a state as "window `w` ended on seat `k`, and the figure window so far has sounded exactly the
anchors in `mask`". The weight of finishing the piece from there sums, over every seat the next cell could open on,
the family's seam onto it times the weight of every cell that leaves it. Weights are rescaled window by
window; only their ratios matter.
"""
from __future__ import annotations

import numpy as np

from composition_model.solo_line_cell_offer import CellOffer
from composition_model.solo_line_cell_weights import BOTH, FLOOR, MASKS, ROOF
from composition_model.solo_line_seam import SeamWeights, weight


def backward(*, offers: tuple[CellOffer, ...], seams: SeamWeights,
             struck: tuple[bool, ...] = (), onto: int) -> list[np.ndarray]:
    """Per cell, a `(seats, 4)` array: the weight of finishing the piece from each seat and mask.

    `struck[i]` says whether the figure window cell `i` ends must have sounded the bass anchor -- the
    clock's own draw. An empty `struck` asks it of every figure window, the clock exempting none.

    The ROOF is asked of every figure window unconditionally: unlike the floor, which the clock may leave
    a window clear of so that the two strands separate, a window HAS a highest note and the plan says
    which pitch it is.

    `onto` is the pitch the piece's STATED final sonority is entered on (S6a, S16): the drawn line stops
    a bar short and the last bar is one held chord, so the chain ends by REACHING for that chord's lowest
    note through the family's own seam, exactly as every other window reaches the next one."""
    assert offers, "a line needs at least one window"
    needs = struck or tuple(True for _o in offers)
    assert len(needs) == len(offers), f"{len(needs)} clock flags for {len(offers)} cells"
    out: list[np.ndarray] = [_final(offer=offers[-1], seams=seams, onto=onto)]
    for index in range(len(offers) - 2, -1, -1):
        found = _step(here=offers[index], ahead=offers[index + 1], beta=out[0], seams=seams)
        if _ends_a_figure(here=offers[index], ahead=offers[index + 1]):
            found = _steered(found=found, needs_floor=needs[index])
        top = found.max()
        assert top > 0, _stuck(here=offers[index], ahead=offers[index + 1], beta=out[0],
                               seams=seams, index=index)
        out.insert(0, found / top)
    return out


def _stuck(*, here: CellOffer, ahead: CellOffer, beta: np.ndarray, seams: SeamWeights,
           index: int) -> str:
    """WHY no line leaves a window: which of the three factors went empty, each counted.

    The product is the family's SEAM onto the next window's seats, times the shapes that window's
    cell offers, times what those can still finish from. A refusal that names none of the three
    sends a reader to the wrong one, and the three fail for entirely different reasons -- a register
    the family never leapt, a phase and bar position it wrote no shape at, and a dead end ahead."""
    joins = _seams(here=here, ahead=ahead, seams=seams)
    return (f"no line leaves window {index} (bar {here.window.seat.bar}) for the one after it. "
            f"This window seats MIDI {here.seats[0]}-{here.seats[-1]}; the next, at bar "
            f"{ahead.window.seat.bar}, seats {ahead.seats[0]}-{ahead.seats[-1]} and its pool holds "
            f"{len(ahead.pool)} shape(s) for {ahead.window.seat.phase}/{ahead.window.place}. The "
            f"family writes {int((joins > 0).sum())} of the {joins.size} seams between those two "
            f"registers, and the next window can finish the piece from {int((beta > 0).sum())} of "
            f"its {beta.size} states.")


def _steered(*, found: np.ndarray, needs_floor: bool) -> np.ndarray:
    """One figure window's weights, PREFERRING the states that sounded the anchors the plan named.

    S21.9, written after three designs each failed in a way that ruled out a direction: the two
    strands are WEIGHTS on the cell, never targets it must hit. They were targets here -- every
    state that had not sounded the roof, and the floor where the clock asked for one, was zeroed --
    and S19.6's refusals are exactly that: a cell asked to touch two planned pitches cannot always
    do it, and BWV 1009 refused 111 seeds of 200.

    The reaching states WIN wherever any of them exists, so where a target could be met this writes
    the line the target wrote; where none can, the window keeps what it has instead of killing the
    piece. The roof is then an OUTPUT the chain is steered toward, and nothing can fail.

    A preference and not a multiplier, because the family supplies no number to multiply by: a
    weight pulled out of the air is an authored constant (L029) and an ordering needs none."""
    wanted = np.zeros_like(found)
    for mask in MASKS:
        if mask & ROOF and (mask & FLOOR or not needs_floor):
            wanted[:, mask] = found[:, mask]
    return wanted if wanted.any() else found


def _final(*, offer: CellOffer, seams: SeamWeights, onto: int) -> np.ndarray:
    """What finishing the piece from each seat of the last DRAWN cell is worth: the family's own seam
    onto `onto`, the stated final sonority's lowest note, and only from a state that has sounded both of
    its bar's anchors.

    The last bar is not drawn (S6a): it is one held chord the model states, whose lowest note S8.13
    measured to be the tonic at its lowest seat in 3 of 3 of the family. So the chain's job at its end is
    to REACH that chord, which is what every other window does to the one after it -- the seam decides
    where the figuration may leave off, and a seat the family never leaps from weighs nothing.

    Before the close was stated the chain instead had to finish ON its own last bar's anchor, because the
    drawn line ran to the final bar itself and that pitch was the piece's last note."""
    found = np.zeros((len(offer.seats), len(MASKS)))
    for index, seat in enumerate(offer.seats):
        found[index, BOTH] = weight(seams=seams, seam=onto - seat)
    assert found.any(), (
        f"bar {offer.window.seat.bar}: no seam the family writes joins any seat of the last drawn cell "
        f"{offer.seats} to the final sonority's lowest note, MIDI {onto}")
    return found


def _step(*, here: CellOffer, ahead: CellOffer, beta: np.ndarray, seams: SeamWeights) -> np.ndarray:
    """One cell back: the seam onto every seat of the next cell, times what that cell can reach.

    A cell carrying mask `m` moves the state from `b` to `b | m`, and both bits run on the one clock: the
    cell that opens a FIGURE WINDOW clears them, whatever came before (S19). A bar line opens a figure
    window, so a bar's first cell starts clear exactly as it did when the roof was the bar's (S14)."""
    kept = ~(BOTH if ahead.window.opens_figure else 0)
    onward = np.stack([sum(ahead.masses[m] @ beta[:, (before & kept) | m] for m in MASKS)
                       for before in MASKS], axis=1)
    return _seams(here=here, ahead=ahead, seams=seams) @ onward


def _seams(*, here: CellOffer, ahead: CellOffer, seams: SeamWeights) -> np.ndarray:
    """`S[i][j]`: the family's share of the seam from a cell ending on seat `i` to one opening on `j`."""
    return np.array([[weight(seams=seams, seam=nxt - last) for nxt in ahead.seats] for last in here.seats])


def _ends_a_figure(*, here: CellOffer, ahead: CellOffer) -> bool:
    """A cell ends its figure window when the cell after it opens one -- the clock BOTH anchors run on
    (S19). A bar line opens one, so this is true at every bar end as well."""
    assert here.window.seat.bar <= ahead.window.seat.bar, "the windows are not in bar order"
    return ahead.window.opens_figure
