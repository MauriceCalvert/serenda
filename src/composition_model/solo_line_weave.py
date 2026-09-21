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

**AND NO WINDOW RESTATES ITS OWN LAST PITCH (#0491).** The deal is `solo_line_weave_deal`, and the
seat the slot before took is struck out of its live set, exactly as `draw_figure` already strikes it
out of the principal figure's path -- so the only repeat a surface can write is one that straddles a
figure-window boundary, which is the beat or half-bar seam where 11 of Bach's own 13 runs of two
sit. It is a legality, not a weight. The checker states the same law over the finished piece
(`checker.piece_checker_repeat_runs`) and fails a piece that breaks it.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import BassAnchor, HarmonicGrid, LineNote, ModelPlan, TopAnchor
from composition_model.solo_line_cell_offer import positions
from composition_model.solo_line_clock import WindowClock
from composition_model.solo_line_tiles import degree
from composition_model.solo_line_weave_deal import deal
from composition_model.solo_line_weave_figure import (LineFigure, draw_figure, fits,
                                                     hold_schedule, realise)
from composition_model.solo_line_windows import LineWindow, windows
from rng import RngSource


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
    taken = deal(plan=plan, cells=len(cells), seats=seats, carries=carries, pinned=pinned,
                 root_offset=seat.anchor_class, rng=rng) if laid is None else laid
    return [LineNote(onset=cells[slot].start, duration=currency, midi=seats[position],
                     degree=degree(seats[position], seat.key))
            for slot, position in enumerate(taken)]
