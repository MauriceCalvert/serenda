"""The solo line's SURFACE as a WEAVE (S4e, `docs/Tier3_Design/cello_prelude.md` S21).

Operator, 2026-09-20: *"two melodies, a soprano and a bass, played as a series of rolling chords... model
this as two separate voices which are woven by the rolling chords"*, and then, choosing between the two
ways S20.5 left open, *"do the second one"*.

S4d drew a CELL -- a contour from the family's vocabulary -- and the two strands were whatever the cell
turned out to touch, which is why the line had to REACH its anchors and why a window that could not reach
them refused the whole seed (S18.1, S19.6). Here the strands are PLACED. Each figure window's slots are
dealt out: some sound the bar's bass anchor, some sound the window's roof, and every slot left states a
chord function drawn from that slot's own measured share. Nothing has to reach anything, so no window can
fail.

**The measurement that makes the filler writable without a contour model.** For an inner chord tone, the
seats of its own member lying strictly between the window's two extremes number exactly ONE 0.79 to 0.99
of the time (`voices.yaml` `filler_seats`; 0.883 in BWV 1007, 0.871 in 1009). Fix the two strands and say
which member a slot states, and the pitch follows. Where two seats exist the model says which Bach took --
the upper, 0.79 of the time in 1007 and 0.83 in 1009 -- and that is the only free choice in the surface.

Everything is in DIATONIC SEATS above the bar's anchor, exactly as `solo_line_cell_offer.positions` counts
them, and every pitch is NATURAL: the grid raises what each chord declares when the line is spelled.

S2.10 is not contradicted. It refuted a FIXED slot-to-chord-member map -- 0 of 81 re-fits keep theirs --
and a per-slot DISTRIBUTION is drawn, not stamped: two windows on the same chord differ.
"""
from __future__ import annotations

from collections.abc import Iterable
from fractions import Fraction

from common.domain import BassAnchor, HarmonicGrid, LineNote, ModelPlan, TopAnchor
from common.domain_weave import MEMBER_STEPS, WEAVE_MEMBERS, WeaveSlot
from composition_model.solo_line_cell_offer import positions
from composition_model.solo_line_clock import WindowClock
from composition_model.solo_line_draw import pick
from composition_model.solo_line_tiles import degree
from composition_model.solo_line_windows import LineWindow, windows
from rng import RngSource

_STEPS = 7


def draw_weave(*, plan: ModelPlan, grid: HarmonicGrid, bass: tuple[BassAnchor, ...],
               top: tuple[TopAnchor, ...], bar_length: Fraction, drawn: WindowClock,
               rng: RngSource) -> tuple[LineNote, ...]:
    """The whole surface of the DRAWN bars, note by note, in onset order.

    The bars handed in are the piece's own less its last: the final bar is not a figure at all but one
    held chord the model states (S6a, `solo_line_close`)."""
    currency = plan.figure.currency
    per_window = plan.weave.slots
    assert plan.figure.window == currency * per_window, (
        f"{plan.model}: a figure window of {plan.figure.window} is not {per_window} slots of {currency}; "
        f"the weave's slot table and the model's figure disagree")
    found = windows(plan=plan, grid=grid, bass=bass, top=top, bar_length=bar_length, cell=currency)
    out: list[LineNote] = []
    for one in _figures(found=found, per_window=per_window):
        out.extend(_window(plan=plan, cells=one, drawn=drawn, currency=currency, rng=rng))
    return tuple(out)


def _figures(*, found: tuple[LineWindow, ...], per_window: int) -> list[tuple[LineWindow, ...]]:
    """The cells regrouped into their figure windows, in order. `windows` is called at the CURRENCY here,
    so one `LineWindow` is one slot and a figure window is `per_window` of them."""
    assert len(found) % per_window == 0, (
        f"{len(found)} slots do not divide into figure windows of {per_window}")
    return [tuple(found[i:i + per_window]) for i in range(0, len(found), per_window)]


def _window(*, plan: ModelPlan, cells: tuple[LineWindow, ...], drawn: WindowClock, currency: Fraction,
            rng: RngSource) -> list[LineNote]:
    """One figure window, dealt out: the bass's slots, the top's slots, and a chord function for the rest."""
    seat = cells[0].seat
    seats = positions(window=cells[0])
    carries, pinned = drawn.state(bar=seat.bar, figure=cells[0].figure)
    taken: dict[int, int] = {}
    # The clock's PIN means precisely that the bass's first strike is slot 0 (`solo_line_clock`), so an
    # unpinned carrying window strikes it anywhere BUT there. Letting slot 0 be drawn again on its own
    # share counted it twice and the bass took the downbeat 0.627 of the time against the model's 0.524,
    # which in turn squeezed the top off a slot it owns 0.238 of the time.
    for slot in _strand_slots(plan=plan, bass=True, forced=(0,) if pinned else (),
                              live=range(len(cells)) if pinned else range(1, len(cells)),
                              carries=carries, rng=rng):
        taken[slot] = 0
    for slot in _strand_slots(plan=plan, bass=False,
                              live=[s for s in range(len(cells)) if s not in taken],
                              forced=(), carries=True, rng=rng):
        taken[slot] = len(seats) - 1
    for slot in range(len(cells)):
        if slot not in taken:
            taken[slot] = _filler(plan=plan, seat_count=len(seats), row=plan.weave.rows[slot],
                                  root_offset=seat.anchor_class, rng=rng)
    return [LineNote(onset=cells[slot].start, duration=currency, midi=seats[position],
                     degree=degree(seats[position], seat.key))
            for slot, position in sorted(taken.items())]


def _strand_slots(*, plan: ModelPlan, bass: bool, live: Iterable[int], forced: tuple[int, ...], carries: bool,
                  rng: RngSource) -> tuple[int, ...]:
    """Which slots of this window a strand sounds: how MANY from the model's own histogram, then WHICH
    weighted by each slot's measured share of that strand.

    The bass answers to the CLOCK (S3f/S3g), which is ear-approved and stays authoritative: a window the
    clock leaves clear sounds no bass at all, and one the clock pinned sounds it on slot 0 whatever else it
    takes. So the bass's count is drawn from the histogram's rows of one or more. The TOP has no clock and
    its histogram keeps its zero -- BWV 1007 writes 2 windows in 84 whose top never sounds, and a strand
    that can rest is the one property a ceiling never had (S18.5)."""
    options = [s for s in live]
    if not carries or not options:
        return ()
    rows = [(float(seen), count) for count, seen in plan.weave.strikes(bass=bass)
            if (count >= 1 or not bass) and count <= len(options)]
    assert rows, (
        f"the model's strike histogram for the {'bass' if bass else 'top'} leaves a window of "
        f"{len(options)} slots no count to draw")
    wanted = pick(options=rows, rng=rng)
    found = [s for s in forced if s in options]
    while len(found) < wanted:
        share = [(_share(plan.weave.rows[s], bass=bass), s) for s in options if s not in found]
        live_share = [(w, s) for w, s in share if w > 0]
        if not live_share:
            break
        found.append(pick(options=live_share, rng=rng))
    return tuple(sorted(found))


def _share(row: WeaveSlot, *, bass: bool) -> float:
    return row.bass_share if bass else row.top_share


def _filler(*, plan: ModelPlan, seat_count: int, row: WeaveSlot, root_offset: int,
            rng: RngSource) -> int:
    """One slot that sounds neither strand: the chord function it states, then the seat that states it.

    The function is drawn over the members that HAVE a seat strictly between the two strands, each at this
    slot's own measured count -- a member with nowhere to sit is not drawn rather than drawn and repaired.
    A window whose strands are adjacent has no interior seat at all, and there the slot sounds one of the
    two strands, weighted as this slot sounds them: that is not a fallback but the only surface a window
    two seats wide has."""
    inside = range(1, seat_count - 1)
    offers = {name: [p for p in inside if _states(position=p, root_offset=root_offset, member=name)]
              for name in WEAVE_MEMBERS}
    live = [(float(row.member(name)), name) for name in WEAVE_MEMBERS
            if row.member(name) > 0 and offers[name]]
    if not live:
        ends = [(row.bass_share, 0), (row.top_share, seat_count - 1)]
        return pick(options=[(w, s) for w, s in ends if w > 0] or [(1.0, seat_count - 1)], rng=rng)
    seats = offers[pick(options=live, rng=rng)]
    if len(seats) == 1:
        return seats[0]
    return seats[0] if rng.random() < plan.weave.two_seats_lower_share else seats[-1]


def _states(*, position: int, root_offset: int, member: str) -> bool:
    """Whether a diatonic seat above the bar's anchor states `member` of the bar's own chord. A non-chord
    tone is a member here as it is in the mine: the seats the triad and its seventh leave over."""
    return (position + root_offset) % _STEPS in MEMBER_STEPS[member]  # lawcheck: L028 diatonic-degree wrap
