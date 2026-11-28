# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units; the chain's values are GRID CELLS (SpinContext.unit each)

"""THE CHAIN of a library subject's spin: after the head, a drawn chain of authored spin operations that fills the
spin budget exactly (subject_quality_first.md P6, amended by addendum A6, 2026-09-29; operator ruling R4). There
is no transition table and no note walk: the chain is drawn by POSITION ROLE from Bach's spin census at the
head's length (ctx.table, counterpoint.spin_table), each operation's parameters by the operation itself
(spin_line / spin_figure / spin_restate).

1. k, the number of DISTINCT operations, is drawn from spin.k[band], never 0; each slot draws its kind by role --
   k new kinds, then non-adjacent reuses of the laid RUN, NEIGH, LEAP_FILL and OSC kinds, at most one broken
   chord (counterpoint.spin_chain_kinds).
2. Each slot's operation is drawn and LAID up to _OPERATION_TRIES times: its levels off the incoming note, its values on
   the metric grid within the time left (spin_lay: its own figure's currency, a restatement's kept rhythm at
   rhythm_kept's odds), judged by the seam predicate spin_seam.admissible on the whole line (R1, D006, A3 clean
   seams -- a restatement entry as one, LEAP_FILL's seam form as its own -- A4's leading-note duty carried, the
   ambitus). Values are laid before the pitches are judged: time is the cheaper refusal. A kind that cannot be
   laid is STRUCK and the slot redraws its kind; the chain ends when no kind is left to draw or no time is left.
3. The leftover is absorbed (counterpoint.spin_chain_leftover): in TIME by the hold (A2) or by the absorbing
   slot -- the chain's last RUN, else its last NEIGH -- re-laid to the exact leftover; failing that, an absorbing
   RUN EXTENDS in notes to a longer length Bach's run.length offers, the later slots moved with it and the line
   re-judged (counterpoint.spin_chain_extend; A6 as amended 2026-09-30) -- never a fresh figure. Otherwise the
   chain is refused (None) and the caller redraws (L021).

The chain leaves exactly the close's budget (lead + final: the caller's `budget` excludes them) and reports,
for the close (A5), the running metric state at its end and the leading-note duties still open there.

FIGURES. An operation lays its notes with its own figure's mined currency (P5): RUN and LEAP_FILL F.scale, a neighbour
V.neighbour and a turn V.turn, ARP F.arpeggio, OSC F.osc_axis; SEQ_NEW F.scale, as the addendum's simulation
laid it (the census names no figure for a fresh sequenced cell); a restatement's fresh values the head class's
figure (gesture_figure.CLASS_FIGURE).
"""
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from functools import partial

from common.constants import SPIN_RESTATEMENT_OPERATIONS, SPIN_OPERATIONS
from counterpoint.gesture_figure import CLASS_FIGURE, currency
from counterpoint.gesture_spin import weighted_key
from counterpoint.spin_chain_kinds import (
    ABSORBING, ARP, LEAP_FILL, NEIGH, OSC, RUN, SEQ_NEW, candidates, draw_k)
from counterpoint.spin_chain_extend import extended
from counterpoint.spin_chain_leftover import ChainSlot, absorb, seated
from counterpoint.spin_lay import lay_restatement, lay_values
from counterpoint.spin_seam import SpinContext, admissible, line_degrees
from counterpoint.spin_table import SPIN_BANDS
from counterpoint.spin_figure import arpeggio_levels, neighbour_levels, pedal_levels
from counterpoint.spin_line import fresh_sequence_levels, leap_fill_levels, leap_fill_seam_form, run_levels
from counterpoint.spin_restate import RESTATE_OPERATIONS, kept_values
from theory.leading_tone_duty import open_duties
from theory.metric_grid import MetricState, state_after

# P5: an operation's parameters are redrawn up to 8 times before its kind is struck -- a retry mechanism parameter,
# like compose_subject's 16 attempts, not a musical decision.
_OPERATION_TRIES: int = 8
_OPERATIONS: dict[str, Callable[..., list[int] | None]] = {
    RUN: run_levels, NEIGH: neighbour_levels, ARP: arpeggio_levels, LEAP_FILL: leap_fill_levels,
    OSC: pedal_levels, SEQ_NEW: fresh_sequence_levels, **RESTATE_OPERATIONS}
assert set(_OPERATIONS) == set(SPIN_OPERATIONS), f"the chain authors {sorted(_OPERATIONS)}, the census names {list(SPIN_OPERATIONS)}"
_FIGURE: dict[str, str] = {RUN: "F.scale", LEAP_FILL: "F.scale", ARP: "F.arpeggio", OSC: "F.osc_axis",
                           SEQ_NEW: "F.scale"}
_NEIGHBOUR_NOTES, _NEIGHBOUR_FIGURE, _TURN_FIGURE = 3, "V.neighbour", "V.turn"   # a (a, a+d, a); a turn is longer


@dataclass(frozen=True)
class SpinChain:
    """A laid chain: the drawn distinct-operation count k, its slots in order, the index among its notes of the held
    note (or None), the running metric state at its end and the leading-note duties still open there (indices
    in the whole line, head included) -- what the close reads."""
    k: int
    slots: tuple[ChainSlot, ...]
    hold: int | None
    state: MetricState
    duties: tuple[int, ...]

    @property
    def levels(self) -> tuple[int, ...]:
        """The chain's pitch levels (level 0 = the head's first note)."""
        return tuple(level for slot in self.slots for level in slot.levels)

    @property
    def cells(self) -> tuple[int, ...]:
        """The chain's values in grid cells, the hold's included."""
        return tuple(value for slot in self.slots for value in slot.cells)


def _figure(kind: str, levels: Sequence[int], ctx: SpinContext) -> str:
    """The figure whose currency lays *kind*'s notes."""
    if kind in SPIN_RESTATEMENT_OPERATIONS:
        return CLASS_FIGURE[ctx.head_class]
    if kind == NEIGH:
        return _NEIGHBOUR_FIGURE if len(levels) == _NEIGHBOUR_NOTES else _TURN_FIGURE
    return _FIGURE[kind]


def _slot(*, kind: str, line: Sequence[int], remaining: int, state: MetricState, ctx: SpinContext,
          rng: random.Random) -> ChainSlot | None:
    """One slot of *kind* after *line*: drawn, laid within *remaining* cells from *state* and judged by the seam
    predicate, up to _OPERATION_TRIES times; None when it cannot be laid."""
    restatement: bool = kind in SPIN_RESTATEMENT_OPERATIONS
    for _ in range(_OPERATION_TRIES):
        levels = _OPERATIONS[kind](incoming=line[-1], rng=rng, ctx=ctx)
        if levels is None:
            continue
        figure: str = _figure(kind, levels, ctx)
        cells = (lay_restatement(kept=kept_values(operation=kind, levels=levels, ctx=ctx), odds=ctx.table.rhythm_kept[kind],
                                 currency=currency(figure), remaining=remaining, state=state, unit=ctx.unit, rng=rng)
                 if restatement else lay_values(currency=currency(figure), n=len(levels), remaining=remaining,
                                                state=state, unit=ctx.unit, rng=rng))
        if cells is not None and admissible(line_levels=line, cand_levels=levels, ctx=ctx, restatement=restatement,
                                            leap_fill_seam=kind == LEAP_FILL and leap_fill_seam_form(levels)):
            return ChainSlot(kind=kind, levels=tuple(levels), cells=tuple(cells), figure=figure)
    return None


def _fill(*, k: int, budget: int, state: MetricState, ctx: SpinContext, rng: random.Random) -> list[ChainSlot]:
    """The chain's slots laid greedily from *state* within *budget* cells, until no time or no kind is left."""
    slots: list[ChainSlot] = []
    line: list[int] = list(ctx.head_levels)
    struck: set[str] = set()
    while budget > 0:
        kinds: dict[str, int] = candidates(used=[slot.kind for slot in slots], k=k, struck=struck, ctx=ctx)
        if not kinds:
            return slots
        kind: str = weighted_key(kinds, sorted(kinds), rng)
        slot = _slot(kind=kind, line=line, remaining=budget, state=state, ctx=ctx, rng=rng)
        if slot is None:
            struck.add(kind)
            continue
        after: MetricState | None = seated(cells=slot.cells, state=state, unit=ctx.unit)
        assert after is not None, f"{slot} does not seat from {state}: spin_lay laid it seated"
        slots.append(slot)
        line.extend(slot.levels)
        state, budget, struck = after, budget - sum(slot.cells), set()
    return slots


def _absorber(slots: Sequence[ChainSlot]) -> int | None:
    """The slot the leftover is laid into: the chain's last RUN, else its last NEIGH (A6), else None. A RUN is
    preferred because it alone can also EXTEND in notes (counterpoint.spin_chain_extend)."""
    for kinds in ((RUN,), tuple(ABSORBING)):
        found: int | None = max((i for i, slot in enumerate(slots) if slot.kind in kinds), default=None)
        if found is not None:
            return found
    return None


def _extend(slots: Sequence[ChainSlot], left: int, *, index: int, state: MetricState, ctx: SpinContext,
            rng: random.Random) -> tuple[ChainSlot, ...] | None:
    """The absorbing RUN at *index* extended in notes to take the *left* cells (counterpoint.spin_chain_extend)."""
    return extended(slots=slots, index=index, extra=left, state=state, ctx=ctx, tries=_OPERATION_TRIES, rng=rng)


def draw_chain(*, ctx: SpinContext, budget: int, band: str, held: int, rng: random.Random) -> SpinChain | None:
    """The spin chain after the head *ctx* carries, laid to exactly *budget* grid cells (the time between the
    head and the close's lead), its k drawn at the continuation's *band* (spin_table.band_of), *held* the hold's
    length in cells (RhythmDraw.breath_cells); None when its leftover cannot be absorbed (the caller redraws)."""
    assert budget > 0 and held > 0 and band in SPIN_BANDS, (
        f"a chain of {budget} cells, a hold of {held}, band {band!r}: a chain fills a positive budget in one of "
        f"{list(SPIN_BANDS)}; a head that leaves no spin time is refused by the caller")
    k: int = draw_k(band=band, ctx=ctx, rng=rng)
    start: MetricState = state_after(values=ctx.head_values, metre=ctx.metre)
    slots: list[ChainSlot] = _fill(k=k, budget=budget, state=start, ctx=ctx, rng=rng)
    absorber: int | None = _absorber(slots)
    extend = (None if absorber is None or slots[absorber].kind != RUN else partial(
        _extend, index=absorber, state=start, ctx=ctx, rng=rng))
    done = absorb(slots=slots, budget=budget, held=held, band=band, absorber=absorber, state=start, table=ctx.table,
                  unit=ctx.unit, tries=_OPERATION_TRIES, rng=rng, extend=extend)
    if done is None:
        return None
    laid, hold = done
    line: list[int] = [*ctx.head_levels, *(level for slot in laid for level in slot.levels)]
    end: MetricState | None = seated(cells=[value for slot in laid for value in slot.cells], state=start,
                                     unit=ctx.unit)
    assert end is not None, f"the chain {laid} does not seat from {start}: every value was laid seated"
    duties = open_duties(levels=line, degrees=line_degrees(levels=line, opening_degree=ctx.opening_degree),
                         key=ctx.home_key, bound_from=ctx.h, natural_minor=ctx.natural_minor)
    return SpinChain(k=k, slots=laid, hold=hold, state=end, duties=duties)
