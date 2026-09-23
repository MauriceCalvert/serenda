"""The line's BASS CLOCK: WHICH figure windows sound the anchor, and which open on it.

S3f and S3g of `docs/Tier3_Design/cello_prelude.md` (S14, its count S14.7). The strike RATE was already
Bach's when the texture was still heard as one voice; what was missing was the MOMENT. The anchor now
sounds at the head of a figure window and nowhere else, which is what makes the lower strand a voice
rather than a low note -- a stream the ear cannot predict does not segregate, and measured on S3e's
output the gaps between strikes inside a bar took eleven different values where every one of BWV 1007's
pedal runs takes exactly one.

Split out of `solo_line_line` at the M008 cap: the clock decides WHEN, `solo_line_line` draws WHAT.

IT IS DRAWN BEFORE THE SOPRANO (S19). A window's roof may only be a pitch the window's own cells can
reach, and what those cells are allowed to do is the clock's to say -- a carrying window's opening cell
has to sound the bass, and every other cell of it has to stay clear. Drawn after the roof, as it was
through S17, the clock left the roof blind to its own realisability and the roof was planned where no
cell could follow. So the clock reads the bars' GROUNDS, which exist before any roof does, and returns
its flags per FIGURE WINDOW; `solo_line_line` reads them onto that window's cells.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.domain import BassAnchor, ModelPlan
from composition_model.solo_line_cell_offer import positions
from composition_model.solo_line_draw import pick
from composition_model.solo_line_windows import BarGround, LineWindow
from rng import RngSource

_PEDAL = "pedal"                    # the anchor kind whose clock is exact, never drawn (S14)
_TWO_STRANDS = 2                    # the seats a window needs before there are two strands to separate


@dataclass(frozen=True)
class WindowClock:
    """Per FIGURE WINDOW in time order, `per_bar` of them to each drawn bar: whether the window sounds
    its bar's bass anchor, and whether it strikes it on its very first note."""
    carries: tuple[bool, ...]
    opens:   tuple[bool, ...]
    per_bar: int

    def __post_init__(self) -> None:
        assert self.per_bar >= 1 and len(self.carries) == len(self.opens), (
            f"a clock of {len(self.carries)} carries and {len(self.opens)} pins, {self.per_bar} a bar")
        assert all(carrying or not opening for carrying, opening in zip(self.carries, self.opens)), (
            "a window that does not sound the anchor cannot open on it")

    def window(self, *, bar: int, figure: int) -> int:
        """Where a bar's figure window sits in the clock. Bars are 1-based and the drawn bars run from 1."""
        found = (bar - 1) * self.per_bar + figure
        assert 0 <= found < len(self.carries), f"bar {bar} window {figure} is outside the clock"
        return found

    def state(self, *, bar: int, figure: int) -> tuple[bool, bool]:
        """`(carries, opens)` for one window -- what the SOPRANO asks before it plans that window's roof."""
        index = self.window(bar=bar, figure=figure)
        return self.carries[index], self.opens[index]


def clock(*, grounds: tuple[BarGround, ...], plan: ModelPlan, bass: tuple[BassAnchor, ...],
          per_bar: int, rng: RngSource) -> WindowClock:
    """The bass CLOCK (S14, its count S14.7), drawn per FIGURE WINDOW.

    HOW MANY of a FREE bar's figure windows carry the anchor is drawn from the model's own strike
    histogram, `clock.strikes_free`, clamped to the bar's window count: this clock lets a window sound the
    anchor at most once, and Bach's extra strikes inside one window are the cell vocabulary's business.
    1009 strikes its anchor ONCE in 33 of its 52 free bars, so most free bars keep two windows clear of it
    -- which is what leaves the bar's ROOF a cell to live in. `strands.yaml`'s 0.95-1.00 share of figure
    windows that sound a bass is a DIFFERENT pitch: each window's own bass, which MOVES inside a free bar,
    where this model plans one anchor for the whole bar (S14.7.3).

    A PEDAL bar draws the same way, from `clock.strikes_pedal` (operator ruling 2026-09-19: *"stop
    focussing on 'this piece' 'that piece'. generalise"*). It used to be EXACT -- every window carrying,
    every one pinned open -- justified as the modal strike period, and that period was measured on BWV
    1007, which is the family's outlier: its six pedal runs are the only ones the mine classes "every
    figure window or faster" among the preludes. Pooled over the grammar's family a pedal bar strikes
    2.078 times with MODE 1 (S17.2), where exactness gives 2 on a 1007-shaped bar and 3 on a 1009-shaped
    one. The free/pedal split stays, because it survives pooling (1.466 against 2.078); only the
    exemption goes.

    The carrying windows are the bar's FIRST ones. The bass front-loads -- it opens the bar 0.45-0.51 --
    and the top arrives at a LATER onset 0.70-0.79 of the time (S13.2), so the roof belongs in the windows
    the bass has left. That asymmetry is measured; an even spread of two strikes over three windows is not.

    The piece's LAST figure window always carries: `solo_line_cell_chain._final` requires the piece's last
    note to BE its bar's anchor -- the tonic at its lowest seat in 3 of 3 of the family (S8.13) -- so an
    exclusive clock that leaves that window off forbids the very note the close arrives on. That was half
    of #0487, and it is why every earlier attempt to lower the rate died in the CLOSE: a lower rate leaves
    the last window off the clock MORE often. The window carries; it is NOT additionally pinned open,
    because `_final` fixes that cell's END and pinning its start as well would decide where a one-cell
    arrival begins, which nothing measured.

    A carrying window OPENS on the anchor at `opens_window` (0.629 / 0.554), and that second draw is what
    makes the period audible -- a strike somewhere in an eight-sixteenth window can fall on any of them.
    The rate is the CONDITIONAL this draw applies -- of the windows that carry the anchor, how many strike
    it first on slot 0, read over the weave's no-adjacency windows (#0491: 39 of 62 in BWV 1007, 87 of
    157 in BWV 1009). It was the marginal over EVERY window (0.524 / 0.437), clear ones included, and a
    marginal applied only to carrying windows pinned a 1007 window 0.41 of the time where Bach's bass
    opens 0.51 of them: the S4e strand gate refused slot 0 at 0.445 against a floor of 0.465.
    It is drawn over a PEDAL too, at the same rate, which is nowhere near the 1.0 that forcing it gave --
    that forced pin was 29% of a piece's cells pinned to the bar's lowest note, what held the tessitura
    down (S15.4). ONE rate for both contexts is a simplification the measurement does not fully back and
    it is recorded rather than split: a carrying pedal window opens 24 of 40 and a carrying free one 15 of
    22 in BWV 1007, but 53 of 79 against 34 of 78 in BWV 1009."""
    assert grounds, "a clock needs at least one bar"
    held = {a.bar for a in bass if a.kind == _PEDAL}
    final = (grounds[-1].bar, per_bar - 1)
    carries: list[bool] = []
    opens: list[bool] = []
    for ground in grounds:
        apex = ground.bar in plan.apex.bars
        # The apex bar is the architecture's, not the clock's: it is already exempt from the gap band
        # (S13.4), so its band can span three octaves and a floor pinned to the first cell would force
        # the whole climb inside one bar, which no seam the family makes can join.
        count = 1 if apex else _carrying(plan=plan, per_bar=per_bar, pedal=ground.bar in held, rng=rng)
        for figure in range(per_bar):
            carrying = figure < count or (ground.bar, figure) == final
            carries.append(carrying)
            opens.append(carrying and not apex and rng.random() < plan.clock.opens_window)
    return WindowClock(carries=tuple(carries), opens=tuple(opens), per_bar=per_bar)


def _carrying(*, plan: ModelPlan, per_bar: int, pedal: bool, rng: RngSource) -> int:
    """How many of a bar's figure windows sound its anchor, drawn from the histogram for its context.

    A bar measured at more strikes than it has windows carries all of them: the surplus is one window
    struck twice, which is the cell's business and not the clock's, so those histogram rows pool."""
    return pick(options=[(float(bars), min(strikes, per_bar))
                         for strikes, bars in plan.clock.strikes(pedal=pedal)], rng=rng)


def struck_cells(*, windows: tuple[LineWindow, ...], drawn: WindowClock) -> tuple[bool, ...]:
    """Per cell, whether the figure window it belongs to must sound the bar's bass anchor."""
    return tuple(drawn.carries[drawn.window(bar=one.seat.bar, figure=one.figure)] for one in windows)


def pinned_cells(*, windows: tuple[LineWindow, ...], drawn: WindowClock) -> tuple[bool, ...]:
    """Per cell, whether it must strike the anchor on its FIRST note -- the cell that opens the window."""
    return tuple(drawn.opens[drawn.window(bar=one.seat.bar, figure=one.figure)] and one.opens_figure
                 for one in windows)


def floors(*, windows: tuple[LineWindow, ...], struck: tuple[bool, ...],
           plan: ModelPlan) -> tuple[bool | None, ...]:
    """Per cell, whether it may sound the bar's bass anchor at all -- the clock, made EXCLUSIVE (S14).

    Exactly the cell that OPENS a carrying figure window sounds it; every other cell of the bar stays
    above it. Letting any cell touch the anchor is what kept the gaps ragged after the grid was pinned:
    the strikes landed on the grid AND between it, so there was still no period to hear.

    A bar the clock does not drive -- the apex bars, whose band is the architecture's and can span three
    octaves -- is left UNCONSTRAINED rather than forbidden, so the bar can still sound its anchor
    somewhere; forbidding it outright leaves the piece's last cell unable to hold both bits at once.

    A window TOO NARROW TO HOLD TWO STRANDS is left unconstrained for the same reason and it is not the
    same case. The exclusivity exists to separate a bass from the line above it; a window whose roof is
    its own floor has one seat, every pitch in it IS the anchor, and forbidding the anchor there forbids
    the window entirely -- `solo_line_cell_offer` then offers no cell at all and the chain refuses the
    piece. Bach writes such a window once in BWV 1009's 254 and never in BWV 1007's 84, so it is rare
    rather than impossible, and when he writes one he is plainly not separating two strands in it."""
    free = set(plan.apex.bars)
    return tuple(None if one.seat.bar in free or len(positions(window=one)) < _TWO_STRANDS
                 else (one.opens_figure and carries)
                 for one, carries in zip(windows, struck))
