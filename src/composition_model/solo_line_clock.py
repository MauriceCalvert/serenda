"""The line's BASS CLOCK: WHICH figure windows sound the anchor, and which open on it.

S3f and S3g of `docs/Tier3_Design/cello_prelude.md` (S14, its count S14.7). The strike RATE was already
Bach's when the texture was still heard as one voice; what was missing was the MOMENT. The anchor now
sounds at the head of a figure window and nowhere else, which is what makes the lower strand a voice
rather than a low note -- a stream the ear cannot predict does not segregate, and measured on S3e's
output the gaps between strikes inside a bar took eleven different values where every one of BWV 1007's
pedal runs takes exactly one.

Split out of `solo_line_line` at the M008 cap: the clock decides WHEN, `solo_line_line` draws WHAT.
"""
from __future__ import annotations

from common.domain import BassAnchor, ModelPlan
from composition_model.solo_line_draw import pick
from composition_model.solo_line_windows import LineWindow
from rng import RngSource

_PEDAL = "pedal"                    # the anchor kind whose clock is exact, never drawn (S14)


def clock(*, windows: tuple[LineWindow, ...], plan: ModelPlan, bass: tuple[BassAnchor, ...],
          rng: RngSource) -> tuple[tuple[bool, ...], tuple[bool, ...]]:
    """The bass CLOCK (S14, its count S14.7), drawn per FIGURE WINDOW and returned per cell: which windows
    must sound the anchor, and which of those strike it on their very first note.

    HOW MANY of a FREE bar's figure windows carry the anchor is drawn from the model's own strike
    histogram, `clock.strikes_free`, clamped to the bar's window count: this clock lets a window sound the
    anchor at most once, and Bach's extra strikes inside one window are the cell vocabulary's business.
    1009 strikes its anchor ONCE in 33 of its 52 free bars, so most free bars keep two windows clear of it
    -- which is what leaves the bar's ROOF a cell to live in. `strands.yaml`'s 0.95-1.00 share of figure
    windows that sound a bass is a DIFFERENT pitch: each window's own bass, which MOVES inside a free bar,
    where this model plans one anchor for the whole bar (S14.7.3).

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

    A carrying window OPENS on the anchor at `opens_window` (0.524 / 0.437), and that second draw is what
    makes the period audible -- a strike somewhere in an eight-sixteenth window can fall on any of them.
    Over a PEDAL the clock is exact rather than drawn: those runs are measurably periodic (1007's are 8,
    8, 2, 8, 8, 16, 8, 2 onsets), it is where a listener can hold a second voice at all, and it is the
    MODE of `clock.strikes_pedal` in both models -- which is asserted here, so a model whose pedal habit
    is not every window fails loudly instead of being made exact against its own measurement."""
    per_bar = 1 + max(one.figure for one in windows)
    _assert_pedal_is_exact(plan=plan, per_bar=per_bar)
    held = {a.bar for a in bass if a.kind == _PEDAL}
    final = (windows[-1].seat.bar, windows[-1].figure)
    carries: dict[tuple[int, int], bool] = {}
    opens: dict[tuple[int, int], bool] = {}
    counts: dict[int, int] = {}
    for one in windows:
        key = (one.seat.bar, one.figure)
        if key in carries:
            continue
        if one.seat.bar in plan.apex.bars:
            # The apex bar is the architecture's, not the clock's: it is already exempt from the gap
            # band (S13.4), so its band can span three octaves and a floor pinned to the first cell
            # would force the whole climb inside one bar, which no seam the family makes can join.
            carries[key], opens[key] = one.figure == 0, False
            continue
        if one.seat.bar in held:
            carries[key], opens[key] = True, True
            continue
        if one.seat.bar not in counts:
            counts[one.seat.bar] = _carrying(plan=plan, per_bar=per_bar, rng=rng)
        carries[key] = one.figure < counts[one.seat.bar] or key == final
        opens[key] = carries[key] and rng.random() < plan.clock.opens_window
    return (tuple(carries[(one.seat.bar, one.figure)] for one in windows),
            tuple(opens[(one.seat.bar, one.figure)] and one.opens_figure for one in windows))


def _carrying(*, plan: ModelPlan, per_bar: int, rng: RngSource) -> int:
    """How many of a FREE bar's figure windows sound its anchor, drawn from the model's own histogram.

    A bar measured at more strikes than it has windows carries all of them: the surplus is one window
    struck twice, which is the cell's business and not the clock's, so those histogram rows pool."""
    return pick(options=[(float(bars), min(strikes, per_bar))
                         for strikes, bars in plan.clock.strikes(pedal=False)], rng=rng)


def _assert_pedal_is_exact(*, plan: ModelPlan, per_bar: int) -> None:
    """The exact pedal clock, checked against the measurement it claims (S14.7.4).

    Over a pedal every window carries; the model's own `strikes_pedal` must say that is its commonest
    bar, or the exactness is an invention. 1007's mode is 2 of its 2 windows and 1009's is 3 of its 3."""
    found = plan.clock.strikes(pedal=True)
    mode = max(found, key=lambda row: row[1])[0]
    assert mode >= per_bar, (
        f"{plan.model}: the commonest pedal bar sounds its anchor {mode} time(s) but the bar holds "
        f"{per_bar} figure window(s), so an exact pedal clock would strike more often than the model "
        f"ever does; its strikes_pedal histogram is {dict(found)}")


def floors(*, windows: tuple[LineWindow, ...], struck: tuple[bool, ...],
            plan: ModelPlan) -> tuple[bool | None, ...]:
    """Per cell, whether it may sound the bar's bass anchor at all -- the clock, made EXCLUSIVE (S14).

    Exactly the cell that OPENS a carrying figure window sounds it; every other cell of the bar stays
    above it. Letting any cell touch the anchor is what kept the gaps ragged after the grid was pinned:
    the strikes landed on the grid AND between it, so there was still no period to hear.

    A bar the clock does not drive -- the apex bars, whose band is the architecture's and can span three
    octaves -- is left UNCONSTRAINED rather than forbidden, so the bar can still sound its anchor
    somewhere; forbidding it outright leaves the piece's last cell unable to hold both bits at once."""
    free = set(plan.apex.bars)
    return tuple(None if one.seat.bar in free else (one.opens_figure and carries)
                 for one, carries in zip(windows, struck))
