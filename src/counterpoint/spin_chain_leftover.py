# Duration convention: whole-note units; the chain's values are GRID CELLS (SpinContext.unit each)

"""THE LEFTOVER of a library spin chain, absorbed in TIME (subject_quality_first.md addendum A2 and A6,
2026-09-29; the chain itself is counterpoint.spin_chain).

The chain lays its slots greedily, each within the time still left (spin_lay.lay_values), until no candidate
kind can be laid; what is then left of its budget is absorbed in TIME, never by a fresh figure (Bob's must-fix,
"fill by reuse, not by fresh figures"), so the chain leaves EXACTLY the close's lead + final:

- THE HOLD (A2) lengthens one laid note to the drawn breath (RhythmDraw.breath_cells) and inserts nothing. Its
  seats are the chain's notes on a beat that the leftover can lengthen with the line still seated
  (spin_lay.hold_seats); its PRESENCE is drawn at hold[band]'s held:total odds only when a seat exists
  (conditioned on feasibility, spin_lay.draw_hold), never drawn and then dropped (L021); its note is drawn over
  the seats by the census's hold_role x hold_operation counts (where in its operation the held note lies, and whether that
  operation is the chain's first). A seat is offered only where the time then still left can be absorbed: the hold
  takes the whole leftover, or it lies BEFORE the absorbing slot, which is re-laid after it.
- THE ABSORBING SLOT -- the chain's last RUN, else its last NEIGH, named by the chain -- is re-laid, its pitches
  kept, to its own time plus the exact leftover (`lay_exact`): its values drawn one at a time from its own
  figure's currency RESTRICTED to the values the running metric state admits AND that leave the rest reachable by
  its remaining notes, renormalised -- a restriction of the mined draw (A2's own form), never a new number; every
  later note must still seat at its shifted onset. Its re-lay is tried as often as an operation is (the chain's
  _OPERATION_TRIES).
- THE EXTENSION (A6 as amended 2026-09-30): an absorbing RUN that cannot take the leftover in its own notes is
  continued in notes by the chain's `extend` callback (counterpoint.spin_chain_extend), which moves the later
  slots and re-judges the line itself.
- Nothing left, or nothing can take it: the chain is refused (None) and the caller redraws (D008, L021).

The hold and the re-lay leave the pitches untouched, so every seam, re-strike and leading-note judgement the
chain made stands; the extension re-judges every one.
"""
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from fractions import Fraction

from counterpoint.gesture_figure import currency
from counterpoint.gesture_spin import cells_for, on_grid, weighted_key
from counterpoint.spin_lay import apply_hold, draw_hold, hold_seats
from counterpoint.spin_table import SpinTable
from theory.metric_grid import MetricState

_START, _INSIDE, _END = "start", "inside", "end"      # hold_role: where in its operation a held note lies
_FIRST, _LATER = "first", "later"                     # hold_operation: the chain's first operation or a later one


@dataclass(frozen=True)
class ChainSlot:
    """One operation of the chain: its kind, its pitch levels (level 0 = the head's first note), the values they are
    laid in (grid cells), and the figure whose currency lays them (a restatement's fresh figure even when it
    keeps its source's values)."""
    kind: str
    levels: tuple[int, ...]
    cells: tuple[int, ...]
    figure: str


def seated(*, cells: Sequence[int], state: MetricState, unit: Fraction) -> MetricState | None:
    """The metric state once *cells* are laid from *state*, or None when one is not admitted there (M1-M3)."""
    for value in cells:
        if not state.admits(value * unit):
            return None
        state = state.after(value * unit)
    return state


def lay_exact(*, figure: str, n: int, total: int, state: MetricState, unit: Fraction,
              rng: random.Random) -> list[int] | None:
    """*n* values in cells from *figure*'s currency summing to exactly *total*: each drawn over the values the
    running *state* admits and that leave the rest reachable by the notes still to lay, renormalised; None when
    an onset admits none."""
    weights: dict[int, float] = on_grid(currency(figure), unit)
    size: dict[int, int] = {den: cells_for(den, unit) for den in weights}
    shortest, longest = min(size.values()), max(size.values())
    laid: list[int] = []
    for after in range(n - 1, -1, -1):
        rest: int = total - sum(laid)
        dens: list[int] = [den for den in weights if state.admits(Fraction(1, den))
                           and after * shortest <= rest - size[den] <= after * longest]
        if not dens:
            return None
        den: int = weighted_key(weights, dens, rng)
        laid.append(size[den])
        state = state.after(Fraction(1, den))
    return laid


def _refilled(slots: Sequence[ChainSlot], cells: Sequence[int]) -> tuple[ChainSlot, ...]:
    """*slots* carrying the flat *cells* back, slot by slot."""
    out: list[ChainSlot] = []
    for slot in slots:
        out.append(replace(slot, cells=tuple(cells[:len(slot.cells)])))
        cells = cells[len(slot.cells):]
    return tuple(out)


def _hold(*, slots: Sequence[ChainSlot], left: int, before: int, held: int, band: str, state: MetricState,
          table: SpinTable, unit: Fraction, rng: random.Random) -> int | None:
    """The chain note the hold lengthens, or None: over the seats the *left* cells can pay for, by role x operation."""
    cells: list[int] = [value for slot in slots for value in slot.cells]
    places: list[tuple[str, str]] = [
        (_START if j == 0 else _END if j == len(slot.cells) - 1 else _INSIDE, _LATER if s else _FIRST)
        for s, slot in enumerate(slots) for j in range(len(slot.cells))]
    seats: tuple[int, ...] = hold_seats(values=cells, state=state, unit=unit, held=held, remaining=sum(cells) + left)
    weights: dict[int, float] = {i: table.hold_role[places[i][0]] * table.hold_operation[places[i][1]] for i in seats
                                 if held - cells[i] == left or i < before}
    return draw_hold(seats=weights, odds=table.hold[band], rng=rng)


def _relaid(*, slots: Sequence[ChainSlot], index: int, extra: int, state: MetricState, unit: Fraction, tries: int,
            rng: random.Random) -> tuple[ChainSlot, ...] | None:
    """*slots* with slot *index* re-laid to its time plus *extra* cells, every later note still seated; None
    when *tries* re-lays find none."""
    start: MetricState | None = seated(cells=[c for slot in slots[:index] for c in slot.cells], state=state,
                                       unit=unit)
    slot: ChainSlot = slots[index]
    later: list[int] = [c for after in slots[index + 1:] for c in after.cells]
    assert start is not None, f"the chain's slots before {index} do not seat from {state}: they were laid seated"
    for _ in range(tries):
        cells = lay_exact(figure=slot.figure, n=len(slot.cells), total=sum(slot.cells) + extra, state=start,
                          unit=unit, rng=rng)
        if cells is not None and seated(cells=[*cells, *later], state=start, unit=unit) is not None:
            return (*slots[:index], replace(slot, cells=tuple(cells)), *slots[index + 1:])
    return None


def absorb(*, slots: Sequence[ChainSlot], budget: int, held: int, band: str, absorber: int | None,
           state: MetricState, table: SpinTable, unit: Fraction, tries: int, rng: random.Random,
           extend: Callable[[Sequence[ChainSlot], int], tuple[ChainSlot, ...] | None] | None,
           ) -> tuple[tuple[ChainSlot, ...], int | None] | None:
    """The chain's *slots* laid to exactly *budget* cells from *state*, and the index (among the chain's notes)
    of its held note or None; None when the leftover can be absorbed neither by the hold, nor by re-laying the
    *absorber* slot (the chain's last RUN, else its last NEIGH, or None), nor by *extend* -- the absorbing RUN
    continued in notes (counterpoint.spin_chain_extend), given the slots and the cells still left; None when the
    absorber is no RUN."""
    left: int = budget - sum(c for slot in slots for c in slot.cells)
    assert left >= 0 and held > 0, f"slots over the budget by {-left} cells, or a hold of {held} cells"
    if not slots:
        return None
    before: int = 0 if absorber is None else sum(len(slot.cells) for slot in slots[:absorber])
    hold: int | None = _hold(slots=slots, left=left, before=before, held=held, band=band, state=state, table=table,
                             unit=unit, rng=rng)
    cells: list[int] = [c for slot in slots for c in slot.cells]
    if hold is not None:
        left -= held - cells[hold]
        slots = _refilled(slots, apply_hold(values=cells, index=hold, held=held))
    if not left:
        return tuple(slots), hold
    if absorber is None:
        return None
    relaid = _relaid(slots=slots, index=absorber, extra=left, state=state, unit=unit, tries=tries, rng=rng)
    if relaid is None and extend is not None:
        relaid = extend(slots, left)
    return None if relaid is None else (relaid, hold)
