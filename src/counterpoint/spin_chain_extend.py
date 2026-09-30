# Duration convention: whole-note units; the chain's values are GRID CELLS (SpinContext.unit each)

"""EXTENSION of a library spin chain's absorbing RUN in NOTES (subject_quality_first.md addendum A6, as amended
2026-09-30; the leftover is counterpoint.spin_chain_leftover, the chain counterpoint.spin_chain).

Why. A6 fills the chain after its k distinct kinds by NON-ADJACENT reuse of a laid RUN, NEIGH, LEAP_FILL or OSC
and absorbs what is left in TIME. With fewer than two reusable kinds laid (k = 1, or k = 2 beside an ARP, a
restatement or a SEQ_NEW) the fill stops after X, Y, X, and in a 2-bar frame the leftover was more than 3 cells in
86% of the refused chains (often 9 or more) -- beyond the hold (at most 3 cells more than the note it lengthens)
and beyond re-laying the absorbing slot's own notes (at most one cell more per note, the mined figure values
being 16ths and 8ths). Measured: 65% of 2-bar chains refused, and the composer's redraws then kept the chains
that happened to draw a high k (median 3 distinct operations in the 3/2+ band against Bach's 2). The judge's own cure,
taken here: a used RUN EXTENDS.

What. The absorbing RUN keeps its entry and its direction and continues by step to a longer length DRAWN from
Bach's run.length at h (spin_table), over the lengths longer than its own -- a restriction of the mined draw,
never a new number; a length is dropped from the draw once tried. Every slot after the run is moved by the same
number of steps, so each later seam keeps its diatonic interval; the whole line is then REPLAYED through the seam
predicate (spin_seam.admissible, slot by slot: a moved slot sits on other degrees, so its realised spelling, the
ambitus, the re-strike count and the leading-note duty are judged again), and every moved SEQ_NEW's BLOCK seams
through spin_seam.clean_seam as the operation judged them where it was drawn (spin_line.block_seams: a block seam
clean on its old degrees can be altered on the new ones -- measured, a fourth moved onto C to G-sharp in A minor);
then the extended run is laid to its own time plus the leftover EXACTLY (spin_chain_leftover.lay_exact) with every
later note still seated. None when no drawn length does it (the chain is refused and the caller redraws, L021).
"""
import random
from collections.abc import Sequence
from dataclasses import replace

from common.constants import SPIN_RESTATEMENT_OPERATIONS
from counterpoint.gesture_spin import weighted_key
from counterpoint.spin_chain_kinds import LEAP_FILL, RUN, SEQ_NEW
from counterpoint.spin_chain_leftover import ChainSlot, lay_exact, seated
from counterpoint.spin_seam import SpinContext, admissible, clean_seam
from counterpoint.spin_line import block_seams, leap_fill_seam_form
from theory.metric_grid import MetricState


def _blocks_clean(*, line: Sequence[int], slot: ChainSlot, ctx: SpinContext) -> bool:
    """Whether *slot*, joined after *line*, keeps every block seam it has clean (only a SEQ_NEW has any)."""
    if slot.kind != SEQ_NEW:
        return True
    joined: list[int] = [*line, *slot.levels]
    return all(clean_seam(levels=joined, at=len(line) + at, ctx=ctx, restatement=True, leap_fill_seam=False)
               for at in block_seams(len(slot.levels)))


def _replayed(slots: Sequence[ChainSlot], ctx: SpinContext) -> bool:
    """Whether every slot of *slots* still joins the line before it under the seam predicate, its block seams
    still clean."""
    line: list[int] = list(ctx.head_levels)
    for slot in slots:
        if not (admissible(line_levels=line, cand_levels=slot.levels, ctx=ctx,
                           restatement=slot.kind in SPIN_RESTATEMENT_OPERATIONS,
                           leap_fill_seam=slot.kind == LEAP_FILL and leap_fill_seam_form(slot.levels))
                and _blocks_clean(line=line, slot=slot, ctx=ctx)):
            return False
        line.extend(slot.levels)
    return True


def _moved(slots: Sequence[ChainSlot], index: int, notes: int) -> tuple[ChainSlot, ...] | None:
    """*slots* with the RUN at *index* continued by step to *notes* notes and every later slot moved with it;
    None when the run has no direction to continue."""
    run: ChainSlot = slots[index]
    assert run.kind == RUN and notes > len(run.levels), f"only a RUN extends, and only to a longer length: {run}"
    way: int = run.levels[1] - run.levels[0] if len(run.levels) > 1 else 0
    if abs(way) != 1:
        return None
    more: int = notes - len(run.levels)
    levels: tuple[int, ...] = (*run.levels, *(run.levels[-1] + way * step for step in range(1, more + 1)))
    later = tuple(replace(slot, levels=tuple(level + way * more for level in slot.levels)) for slot in slots[index + 1:])
    return (*slots[:index], replace(run, levels=levels), *later)


def extended(*, slots: Sequence[ChainSlot], index: int, extra: int, state: MetricState, ctx: SpinContext,
             tries: int, rng: random.Random) -> tuple[ChainSlot, ...] | None:
    """*slots* with the RUN at *index* extended in notes and laid to its time plus *extra* cells, every later
    slot moved with it and the line replayed through the seam predicate; None when no drawn length does it."""
    run: ChainSlot = slots[index]
    lengths: dict[object, int] = {n: c for n, c in ctx.table.offered(RUN, "length").items()
                                  if isinstance(n, int) and n > len(run.levels) and c > 0}
    start: MetricState | None = seated(cells=[c for slot in slots[:index] for c in slot.cells], state=state,
                                       unit=ctx.unit)
    later: list[int] = [c for slot in slots[index + 1:] for c in slot.cells]
    assert start is not None, f"the chain's slots before {index} do not seat from {state}: they were laid seated"
    while lengths:
        notes = weighted_key(lengths, sorted(lengths), rng)
        del lengths[notes]
        moved = _moved(slots, index, int(notes))
        if moved is None or not _replayed(moved, ctx):
            continue
        for _ in range(tries):
            cells = lay_exact(figure=run.figure, n=int(notes), total=sum(run.cells) + extra, state=start,
                              unit=ctx.unit, rng=rng)
            if cells is not None and seated(cells=[*cells, *later], state=start, unit=ctx.unit) is not None:
                return (*moved[:index], replace(moved[index], cells=tuple(cells)), *moved[index + 1:])
    return None
