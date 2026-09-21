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

**AND THAT IS ALSO WHY THE PIECE HAD NO FIGURE (#0513, S11).** A per-slot distribution drawn afresh
at every window reproduces the model's average window and destroys the one thing that made the source
a piece: Bach picks a figure and HOLDS it. His commonest window shape covers one window in five and
runs in stretches of mean 5.3-6.3; this surface covered 0.024 in runs of ONE, and blind Bob refused an
error-clean piece for it. So a piece now draws ONE principal figure (`solo_line_weave_figure`) and
holds it over stretches of `figure_hold_windows`, the genre's own dial. Between stretches every window
is dealt out exactly as it was before, and a window that cannot state the figure deals its slots out
too -- so the S4e law above still holds entire: no window can fail.
"""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from fractions import Fraction

from common.domain import BassAnchor, HarmonicGrid, LineNote, ModelPlan, TopAnchor
from common.domain_weave import MEMBER_STEPS, WEAVE_MEMBERS, WeaveSlot
from composition_model.solo_line_cell_offer import positions
from composition_model.solo_line_clock import WindowClock
from composition_model.solo_line_draw import pick
from composition_model.solo_line_tiles import degree
from composition_model.solo_line_weave_figure import (LineFigure, draw_figure, fits,
                                                     hold_schedule, realise)
from composition_model.solo_line_windows import LineWindow, windows
from rng import RngSource

_STEPS = 7


@dataclass(frozen=True)
class WovenSurface:
    """A piece's woven surface: its notes in onset order, and which figure windows HELD the piece's
    principal figure (#0513).

    The mask is not decoration. A held window does not draw from the model's per-slot table at all --
    the figure has already said what each slot sounds -- so any reading of how faithfully this surface
    reproduces that table is a reading of the FREE windows, and one taken over both populations is
    measuring two different generators at once."""
    notes: tuple[LineNote, ...]
    held:  tuple[bool, ...]


def draw_weave(*, plan: ModelPlan, grid: HarmonicGrid, bass: tuple[BassAnchor, ...],
               top: tuple[TopAnchor, ...], bar_length: Fraction, drawn: WindowClock, hold: int,
               rng: RngSource) -> WovenSurface:
    """The whole surface of the DRAWN bars, note by note, in onset order.

    The bars handed in are the piece's own less its last: the final bar is not a figure at all but one
    held chord the model states (S6a, `solo_line_close`).

    The piece states ONE principal figure and HOLDS it over stretches of `hold` windows
    (`solo_line_weave_figure`, finding #0513): Bach's commonest window shape covers one window in five
    and runs in stretches of mean 5.3-6.3, where a surface drawn afresh at every window covered 0.024
    in runs of one. Between stretches every window draws exactly as it did before."""
    currency = plan.figure.currency
    per_window = plan.weave.slots
    assert plan.figure.window == currency * per_window, (
        f"{plan.model}: a figure window of {plan.figure.window} is not {per_window} slots of {currency}; "
        f"the weave's slot table and the model's figure disagree")
    found = windows(plan=plan, grid=grid, bass=bass, top=top, bar_length=bar_length, cell=currency)
    grouped = _figures(found=found, per_window=per_window)
    opening = _opens(grouped=grouped)
    figure = draw_figure(weave=plan.weave, height=len(positions(window=opening)) - 1,
                         root_offset=opening.seat.anchor_class, rng=rng)
    room = tuple(fits(figure=figure, height=len(positions(window=one[0])) - 1) for one in grouped)
    held = hold_schedule(room=room, hold=hold)
    out: list[LineNote] = []
    before: tuple[int, ...] | None = None
    for one, holding in zip(grouped, held):
        written = _window(plan=plan, cells=one, drawn=drawn, currency=currency, rng=rng,
                          figure=figure if holding else None, before=before)
        before = tuple(note.midi for note in written)
        out.extend(written)
    return WovenSurface(notes=tuple(out), held=held)


def _opens(*, grouped: list[tuple[LineWindow, ...]]) -> LineWindow:
    """The window the piece's principal figure is drawn over: the first one at its MEDIAN register.

    A figure is only worth holding if the piece can state it, and the interior of a held window sits
    within ONE seat of the figure's own, so a window much narrower than the one the figure was drawn
    in cannot state it at all. Drawn over the OPENING window -- the musically obvious choice, since
    all six of the family open on their figure -- four pieces in twelve held no figure anywhere and
    the coverage fell to 0.108; drawn over the median it is three in twelve and 0.151. The difference
    is not a metric, it is whether the piece has a figure at all, and the cause is measured: this
    Form's roofs swing wider than the family's own 11-17 semitone strand gap (`surface.yaml`
    `gap_spread_semitones`), so one window's width is an accident and the median is the register the
    piece actually sustains. The first stretch still opens the piece wherever the opening windows can
    state what was drawn -- `hold_schedule` scans from window 0.

    One seat is legal (`solo_line_cell_offer.positions`: a window whose roof IS its floor is a window
    of a single pitch) and a figure cannot be drawn in it -- there is nowhere to move -- so the
    median is taken over the windows that offer a register. Such a window is rare, once in BWV 1009's
    254 and never in 1007's 84, but refusing the seed for one would break S4e's own law that no seed
    fails for want of a line."""
    found = sorted((len(positions(window=one[0])), index) for index, one in enumerate(grouped)
                   if len(positions(window=one[0])) > 1)
    assert found, "no window of the piece offers two seats; there is no line here, never mind a figure"
    return grouped[found[(len(found) - 1) // 2][1]][0]


def _figures(*, found: tuple[LineWindow, ...], per_window: int) -> list[tuple[LineWindow, ...]]:
    """The cells regrouped into their figure windows, in order. `windows` is called at the CURRENCY here,
    so one `LineWindow` is one slot and a figure window is `per_window` of them."""
    assert len(found) % per_window == 0, (
        f"{len(found)} slots do not divide into figure windows of {per_window}")
    return [tuple(found[i:i + per_window]) for i in range(0, len(found), per_window)]


def _window(*, plan: ModelPlan, cells: tuple[LineWindow, ...], drawn: WindowClock, currency: Fraction,
            figure: LineFigure | None, before: tuple[int, ...] | None,
            rng: RngSource) -> list[LineNote]:
    """One figure window: the principal figure re-voiced onto it, or the slots dealt out afresh.

    `figure` is the piece's own where this window HOLDS it and None where it does not, and
    `before` is what the window ahead of it sounded. A held window that cannot state the figure --
    its register is too narrow for the profile, or the only way it could write it is by restating
    `before` note for note -- deals its slots out like any other, which is the device rule of S10.3c:
    laid whole, and only where it fits."""
    seat = cells[0].seat
    seats = positions(window=cells[0])
    carries, pinned = drawn.state(bar=seat.bar, figure=cells[0].figure)
    laid = None if figure is None else realise(weave=plan.weave, figure=figure, seats=seats,
                                               root_offset=seat.anchor_class, before=before, rng=rng)
    taken = _slots(plan=plan, cells=cells, seats=seats, carries=carries, pinned=pinned,
                   root_offset=seat.anchor_class, rng=rng) if laid is None else laid
    return [LineNote(onset=cells[slot].start, duration=currency, midi=seats[position],
                     degree=degree(seats[position], seat.key))
            for slot, position in enumerate(taken)]


def _slots(*, plan: ModelPlan, cells: tuple[LineWindow, ...], seats: tuple[int, ...], carries: bool,
           pinned: bool, root_offset: int, rng: RngSource) -> tuple[int, ...]:
    """One window dealt out: the bass's slots, the top's slots, and a chord function for the rest."""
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
                                  root_offset=root_offset, rng=rng)
    return tuple(position for _slot, position in sorted(taken.items()))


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
