# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units; the draft is assembled in GRID CELLS (the window unit each)

"""ONE DRAFT of a LIBRARY subject (subject_quality_first.md P6, amended by the addendum, 2026-09-29; operator
rulings R2, R4 and E1): Bach's head, a drawn chain of spin operations, and a close onto a degree drawn from Bach's
endings -- constructed, never solved, never repaired. The library composer (counterpoint.subject_library_compose)
judges the draft WHOLE and redraws it; the canons keep counterpoint.gesture_compose, untouched.

1. THE HEAD: a voice-faithful Bach head of the scheduled class on a rhythm Bach played on it
   (gesture_head.draw_library_head), seated on the frame's downbeat at the opening degree.
2. THE CLOSE'S VALUES, drawn BEFORE the chain (library_close.draw_close_values; A5 step 4, time first): Bach's
   (lead, final) value pair that seats backward from the frame's end.
3. THE CHAIN (spin_chain.draw_chain, A6) fills EXACTLY the time between the head and the lead: its budget is the
   frame's cells less the head's, the lead's and the final's; its k is drawn at the band of the CONTINUATION's
   duration (spin_table.band_of over the time after the head, the close included -- what Bach's census
   measured, each subject to its answer); its hold is the drawn breath (RhythmDraw.breath_cells), a lengthening.
4. THE CLOSE (library_close.library_close): the final degree from Bach's endings over all seven degrees (E1),
   one lead onto it, laid from the metric state the chain ends in.

A step that cannot be met refuses the draft with its NAMED cause (DRAFT_REFUSALS), so the composer redraws and
the census can say why: `no_close_values` (no pair of Bach's seats at the frame's end), `no_spin_time` (the head
and the close's values leave no time for an operation), `chain` (the chain's leftover could not be absorbed), `close`
(no lead and final qualify).

ZONES are truthful: kopfmotiv = the head, fortspinnung = the chain, kadenz = the lead and the final. The GESTURE
records the recipe -- the head's class and shape, each operation's kind and note count, the hold after the operation whose
note it lengthens, the close's two values -- e.g. 'arpeggio(0, 2, 4)+run(4)+hold(1/4)+neigh(3)+close(1/8,1/4)',
never a quote character (the manifest writes it as a quoted scalar).
"""
import random
from dataclasses import dataclass
from fractions import Fraction

from counterpoint.gesture_head import draw_library_head
from counterpoint.gesture_rhythm import RhythmDraw
from counterpoint.gesture_spin import Note
from counterpoint.library_close import draw_close_values, library_close
from counterpoint.spin_chain import SpinChain, draw_chain
from counterpoint.spin_seam import SpinContext
from counterpoint.spin_table import band_of, spin_tables
from theory.metre import bar_length

NO_CLOSE_VALUES, NO_SPIN_TIME, CHAIN, CLOSE = "no_close_values", "no_spin_time", "chain", "close"
DRAFT_REFUSALS: tuple[str, ...] = (NO_CLOSE_VALUES, NO_SPIN_TIME, CHAIN, CLOSE)
CLOSE_NOTES: int = 2   # A5: exactly one lead, then the final


@dataclass(frozen=True)
class DraftOperation:
    """One operation of a draft's chain: its kind, the index of its first note in the whole line, its note count."""
    kind: str
    start: int
    notes: int


@dataclass(frozen=True)
class LibraryDraft:
    """A drafted library subject: the operation context it was drawn in (the head, the key, the metre, the grid unit),
    the whole line's pitch levels (level 0 = the head's first note) and values in grid cells, its chain's operations
    in order (tiling the notes between the head and the close), the chain's DRAWN distinct-operation count k, the
    index in the whole line of the note its hold lengthened (None: no hold), and its recipe."""
    ctx: SpinContext
    levels: tuple[int, ...]
    cells: tuple[int, ...]
    operations: tuple[DraftOperation, ...]
    k: int
    hold: int | None
    gesture: str

    def __post_init__(self) -> None:
        tiles: list[int] = [self.ctx.h] + [operation.start + operation.notes for operation in self.operations]
        assert (len(self.levels) == len(self.cells) and tuple(c * self.ctx.unit for c in self.cells[:self.ctx.h])
                == self.ctx.head_values and self.levels[:self.ctx.h] == self.ctx.head_levels
                and [operation.start for operation in self.operations] == tiles[:-1] and tiles[-1] == self.chain_end
                and self.k >= 1 and (self.hold is None or self.ctx.h <= self.hold < self.chain_end)), (
            f"draft {self.gesture!r}: {len(self.levels)} levels, {len(self.cells)} values, operations {self.operations}, k "
            f"{self.k}, hold {self.hold}: the line opens with its head, its operations tile the notes from the head to the "
            f"{CLOSE_NOTES}-note close, k is a drawn count and a hold lies in the chain")

    @property
    def chain_end(self) -> int:
        """The index of the close's lead: the chain's notes end here."""
        return len(self.levels) - CLOSE_NOTES


def _recipe(ctx: SpinContext, chain: SpinChain, closing: list[Note]) -> str:
    """The draft's gesture: head class and shape, each operation, the hold after its operation, the close's values."""
    parts: list[str] = [f"{ctx.head_class}{ctx.head_levels}"]
    seen: int = 0
    for slot in chain.slots:
        parts.append(f"{slot.kind}({len(slot.levels)})")
        if chain.hold is not None and seen <= chain.hold < seen + len(slot.levels):
            parts.append(f"hold({chain.cells[chain.hold] * ctx.unit})")
        seen += len(slot.levels)
    (_lead, lead_cells), (_final, final_cells) = closing
    return "+".join([*parts, f"close({lead_cells * ctx.unit},{final_cells * ctx.unit})"])


def _drafted(ctx: SpinContext, chain: SpinChain, closing: list[Note]) -> LibraryDraft:
    """The draft of the head in *ctx*, its *chain* and its *closing* lead and final."""
    starts: list[int] = [ctx.h]
    for slot in chain.slots:
        starts.append(starts[-1] + len(slot.levels))
    operations = tuple(DraftOperation(kind=slot.kind, start=start, notes=len(slot.levels))
                  for slot, start in zip(chain.slots, starts))
    head_cells: tuple[int, ...] = tuple(int(value / ctx.unit) for value in ctx.head_values)  # time over time
    return LibraryDraft(ctx=ctx, levels=(*ctx.head_levels, *chain.levels, *(level for level, _ in closing)),
                        cells=(*head_cells, *chain.cells, *(cells for _, cells in closing)), operations=operations,
                        k=chain.k, hold=None if chain.hold is None else ctx.h + chain.hold,
                        gesture=_recipe(ctx, chain, closing))


def library_draft(*, cls: str, metre: tuple[int, int], n_bars: int, home_key: str, opening_degree: int,
                  natural_minor: bool = False,
                  drawn: RhythmDraw, head_rhythm_policy: str, rng: random.Random) -> LibraryDraft | str:
    """One draft of a library subject of head class *cls* filling *n_bars* bars of *metre* in *home_key* from
    *opening_degree*, on the subject's *drawn* rhythm envelope (its window and breath); a named refusal of
    DRAFT_REFUSALS when a step cannot be met (the caller redraws)."""
    unit: Fraction = drawn.window.unit
    end: Fraction = bar_length(metre) * n_bars
    head = draw_library_head(cls=cls, window=drawn.window, start_degree=opening_degree, rng=rng,
                             rhythm_policy=head_rhythm_policy)
    values: tuple[int, int] | None = draw_close_values(end=end, metre=metre, unit=unit, rng=rng)
    if values is None:
        return NO_CLOSE_VALUES
    after_head: Fraction = (end - sum(head.durations)) / unit     # the time after the head, in grid cells
    assert after_head.denominator == 1, f"head values {head.durations} are off the {unit} grid of the window"
    budget: int = int(after_head) - sum(values)
    if budget <= 0:
        return NO_SPIN_TIME
    h: int = len(head.pitch_levels)
    ctx = SpinContext(head_levels=tuple(head.pitch_levels), head_values=tuple(head.durations), head_class=cls,
                      opening_degree=opening_degree, home_key=home_key, metre=metre, h=h, table=spin_tables()[h],
                      unit=unit, natural_minor=natural_minor)
    chain: SpinChain | None = draw_chain(ctx=ctx, budget=budget, band=band_of(end - sum(head.durations)),
                                         held=drawn.breath_cells, rng=rng)
    if chain is None:
        return CHAIN
    closing: list[Note] | None = library_close(line_levels=[*ctx.head_levels, *chain.levels], ctx=ctx,
                                               state=chain.state, values=values, rng=rng)
    return CLOSE if closing is None else _drafted(ctx, chain, closing)
