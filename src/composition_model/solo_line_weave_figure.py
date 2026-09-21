"""The piece's PRINCIPAL FIGURE, and the STRETCHES over which the weave holds it (finding #0513).

Blind Bob, on an error-clean 42-bar prelude: *"There is no figure. Bars 1-41 never restate a shape
[...] the piece has no memory, no argument, and no reason to be forty-one bars long rather than ten."*
The measurement behind him is categorical and it is in `cello_prelude_rules_layer.md` S11: at the
generator's own unit, over each piece's OWN figure window, **Bach's commonest window shape covers one
window in five** -- 0.195 in BWV 1007, 0.202 in 1009, 0.411 in 1010 -- and it is never scattered:
it runs in STRETCHES of mean 5.3 to 6.3 windows, and 1007's first stretch is its opening four bars
entire. The weave covered 0.024 in runs of ONE, because every window drew its slots afresh from a
per-slot marginal. That is the `bars_per_phase` fault S9 answered, one level down.

WHAT IS HELD IS THE SEAT PATH, AND THE CORPUS SETTLES HOW FAR IT MAY MOVE. The first build of this
module held the PROFILE alone -- the sign times (0 repeat, 1 step, 2 leap) -- and let each held window
redraw its leap sizes freely inside the profile. The share went 0.024 to 0.159 and blind Bob refused
it again on the same fault, with the diagnosis: *"bar 1 does not even hold its own anchor -- its low C
falls at sixteenths 1, 6, 11, 16 [...] and bars 2 and 3 do not keep it. A bass is built from metrical
regularity. It cannot be built from notes that turn up when they please."* He is right and so is
`solo_line_tiles.refits`, which measured Bach's own re-voicing years before this module: **his moved
notes go by STEP, 39 of 43, and the bass, when it holds, holds.** So a held window takes the figure's
own seat path, each slot moved by AT MOST ONE SEAT and each slot the figure gave to the bass not
moved at all. That is what a listener can hold: the same figure, one seat wider or narrower, over a
different chord in a different register.

This is why the finding's own table is measured on the PROFILE and not on exact intervals -- Bach is
40 of 42 bars distinct on exact intervals, no separation at all -- while what the generator holds is
tighter than a profile. The profile is the MEASURE; the seat path is the MECHANISM, and it implies
the measure.

**TWO THINGS THE CORPUS FORBIDS A HELD FIGURE, and both were measured before this module existed.**

- *It states no REPEAT link.* Bach's repeat rate is 25 links in 2280 (0.0110), runs of three are all
  six BWV 1007's own and a stopped pitch never sounds three times running (finding #0491). A repeat
  inside a held figure is not one repeat, it is one per window of every stretch -- the first build of
  this module drew a figure that doubled its bass and the checker refused the piece for a literal
  triple loop. So the figure is drawn with the repeat move excluded, at its source.
- *It never restates its predecessor NOTE FOR NOTE.* Bach is 40 of 42 bars distinct on exact
  intervals; holding a contour is not repeating a bar, and over a pedal, where the seats do not move
  at all, holding the path unmoved would be exactly that.

**A window that cannot lay it does not lay it** (the rule `cello_prelude_rules_layer.md` S10.3c
states for a device: drawn whole, and only where it fits). A window too narrow for the figure's own
register, or one whose only reading of it would restate the window before note for note, draws as the
weave always did. Nothing is clamped into place and no window becomes unfillable.

THE HOLD LENGTH IS A DIAL (operator ruling 2026-09-21, in #0513): *"leave the hold length as a dial"*
the operator can lengthen after hearing it. It is the genre file's `figure_hold_windows:`, never a
constant here. What IS a constant here is the family's measured COVERAGE -- the spine 0.200, which
BWV 1007 and 1009 give to three decimals over two metres and two window grains -- and it is what turns
a hold length into a period. One shape held for the WHOLE piece is REFUSED by the same ruling: it
risks a monotone forty-bar piece.
"""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from common.domain_weave import PlanWeave
from composition_model.solo_line_weave_seats import BASS, pick_seat
from rng import RngSource

# The share of a prelude's figure windows the family's principal shape covers: 0.200 in BWV 1007 and
# 0.203 in BWV 1009, two metres and two window grains (#0513). A spine, not a band, and it is what
# spaces the stretches -- the hold LENGTH beside it is the operator's dial.
_FAMILY_SHARE: float = 0.200
# How far one slot of a held window may sit from the figure's own seat: ONE, and Bach's own measure
# (`solo_line_tiles`: his moved notes go by step, 39 of 43). The BASS does not move at all.
_REACH: int = 1
_LEAP: int = 2                  # the profile token of a move of two diatonic seats or more


@dataclass(frozen=True)
class LineFigure:
    """The piece's figure: the seat each slot takes, and the height of the window it was drawn over.

    The height is not decoration. A slot that took the BASS took the window's floor and a slot that
    took the ROOF took its ceiling, and those two are the weave's two STRANDS -- they are held as the
    ends of whatever window states the figure, never as the seat numbers they happened to have here.
    Only the seats between them are held as numbers, and those move by at most one."""
    seats:  tuple[int, ...]
    height: int

    def __post_init__(self) -> None:
        assert self.height >= 1, (
            f"a figure is drawn over a window of at least two seats, got height {self.height}")
        assert self.seats and all(BASS <= seat <= self.height for seat in self.seats), (
            f"the figure {self.seats} leaves its own window of {self.height + 1} seats")
        assert all(a != b for a, b in zip(self.seats, self.seats[1:])), (
            f"the figure {self.seats} states a repeat link; Bach's rate is 0.0110 (#0491)")

    @property
    def profile(self) -> tuple[int, ...]:
        """Its SHAPE: each move as the sign times 0 repeat, 1 step, 2 leap.

        A diatonic step is 1 or 2 semitones on both scales and two steps are 3 or 4, so a seat move
        of 0, 1 or 2-and-more IS its own profile token and the shape reads off the path alone."""
        return tuple((1 if b > a else -1) * min(abs(b - a), _LEAP)
                     for a, b in zip(self.seats, self.seats[1:]))


def fits(*, figure: LineFigure, height: int) -> bool:
    """Whether a window of `height` + 1 seats could state the figure at all.

    It reads the register alone, so a stretch can be PLACED before a note of it is drawn -- which is
    S10.3c's rule for a harmonic device read onto the surface: drawn whole, and laid only where it
    fits. A blind stretch laid on a window a third wide simply does not happen there, and what the
    ear then hears is a figure that appears and vanishes."""
    return bool(_reachable(figure=figure, height=height)[0])


def hold_schedule(*, room: tuple[bool, ...], hold: int) -> tuple[bool, ...]:
    """Which of the piece's figure windows hold the principal figure, over `room` -- per window,
    whether its register could state the figure.

    The first stretch opens the piece -- BWV 1007's is its opening four bars entire -- and one begins
    every `hold / 0.200` windows after it, so the family's coverage is reproduced by construction at
    whatever length the dial is set to. A stretch is laid on the first run of `hold` windows that can
    ALL state the figure: a stretch broken in the middle by a window a third wide is not a stretch,
    and the piece's register moves far more than the family's own 11-17 semitone spread."""
    assert hold >= 1, f"a figure is held over at least one window, not {hold}"
    period = round(hold / _FAMILY_SHARE)
    held = [False] * len(room)
    start = 0
    for first in _starts(room=room, hold=hold):
        if first < start:
            continue
        held[first:first + hold] = [True] * hold
        start = first + period
    return tuple(held)


def _starts(*, room: tuple[bool, ...], hold: int) -> list[int]:
    """Every window at which `hold` consecutive windows could all state the figure."""
    return [first for first in range(len(room) - hold + 1) if all(room[first:first + hold])]


def draw_figure(*, weave: PlanWeave, height: int, root_offset: int,
                rng: RngSource) -> LineFigure:
    """The piece's PRINCIPAL FIGURE as a seat path, drawn once over its opening window's register.

    It opens on the BASS, which is the clock's own meaning of a pinned window and the family's habit
    -- every prelude of it opens on its bass, and a stretch whose figure never touched the lower
    strand would silence one half of a compound melody for bars at a time. Each slot after it is
    drawn from the model's own weights for that slot, with the seat the slot before took excluded:
    the figure states no repeat link (#0491)."""
    assert height >= 1, (
        f"the opening window offers {height + 1} seat(s); a figure needs a register to move in")
    found = [BASS]
    for row in weave.rows[1:]:
        found.append(pick_seat(row=row, live=[p for p in range(height + 1) if p != found[-1]],
                               height=height, root_offset=root_offset, rng=rng))
    return LineFigure(seats=tuple(found), height=height)


def realise(*, weave: PlanWeave, figure: LineFigure, seats: tuple[int, ...], root_offset: int,
            before: tuple[int, ...] | None, rng: RngSource) -> tuple[int, ...] | None:
    """The figure re-voiced onto one window, as a seat position per slot -- or None.

    None means this window cannot state the figure: its register is too narrow for the path even at
    one seat's reach, or the only reading left would restate `before` -- the pitches of the window
    ahead of it -- note for note. Every path is drawn from the positions the rest of the figure can
    still be completed from, so nothing is repaired into place."""
    assert len(figure.seats) == len(weave.rows), (
        f"a figure of {len(figure.seats)} slots against a weave of {len(weave.rows)}")
    height = len(seats) - 1
    open_at = _reachable(figure=figure, height=height)
    if not open_at[0]:
        return None
    found = _walk(weave=weave, shape=figure.profile, seats=seats, root_offset=root_offset,
                  before=before, open_at=open_at, rng=rng)
    assert found is None or LineFigure(seats=found, height=height).profile == figure.profile, (
        f"{found} does not write the figure {figure.seats}; the reach never changes a profile token")
    return found


def _walk(*, weave: PlanWeave, shape: tuple[int, ...], seats: tuple[int, ...], root_offset: int,
          before: tuple[int, ...] | None, open_at: list[frozenset[int]],
          rng: RngSource) -> tuple[int, ...] | None:
    """The forward draw, slot by slot, refusing the one path that would restate `before` exactly."""
    height = len(seats) - 1
    opening = _fresh(live=open_at[0], seats=seats, before=before, slot=0, last=not shape)
    if not opening:
        return None
    found = [pick_seat(row=weave.rows[0], live=opening, height=height, root_offset=root_offset,
                       rng=rng)]
    for index, token in enumerate(shape):
        live = _fresh(live=[p for p in _moves(position=found[-1], token=token, height=height)
                            if p in open_at[index + 1]],
                      seats=seats, before=before, slot=index + 1,
                      last=index + 1 == len(shape) and _same(seats=seats, found=found, before=before))
        if not live:
            return None
        found.append(pick_seat(row=weave.rows[index + 1], live=live, height=height,
                               root_offset=root_offset, rng=rng))
    return tuple(found)


def _same(*, seats: tuple[int, ...], found: list[int], before: tuple[int, ...] | None) -> bool:
    """Whether the path so far sounds exactly what the window ahead of it sounded."""
    return before is not None and tuple(seats[p] for p in found) == before[:len(found)]


def _fresh(*, live: Iterable[int], seats: tuple[int, ...], before: tuple[int, ...] | None,
           slot: int, last: bool) -> list[int]:
    """`live`, less the one seat that would complete a note-for-note restatement of `before`."""
    if not last or before is None:
        return sorted(live)
    return sorted(p for p in live if seats[p] != before[slot])


def _reach(*, figure: LineFigure, slot: int, height: int) -> frozenset[int]:
    """Where one slot of a held window may sit.

    A slot the figure gave to a STRAND takes that strand here: the bass its floor, the roof its
    ceiling -- *the bass, when it holds, holds*, and a lower strand whose metrical place shifts from
    window to window is not a strand at all. Every other slot sits within ONE seat of the figure's
    own, which is Bach's own re-voicing reach (`solo_line_tiles`: his moved notes go by step, 39 of
    43). Holding a strand by its SEAT NUMBER instead would make the figure statable only in windows
    of the very height it was drawn in, and this Form's roofs swing far wider than that."""
    seat = figure.seats[slot]
    if seat == BASS:
        return frozenset({BASS})
    if seat == figure.height:
        return frozenset({height})
    return frozenset(p for p in range(seat - _REACH, seat + _REACH + 1) if BASS <= p <= height)


def _reachable(*, figure: LineFigure, height: int) -> list[frozenset[int]]:
    """Per slot, the seats within reach of the figure FROM WHICH the rest of it can still be written."""
    found = [_reach(figure=figure, slot=len(figure.seats) - 1, height=height)]
    for index, token in reversed(list(enumerate(figure.profile))):
        ahead = found[0]
        found.insert(0, frozenset(
            p for p in _reach(figure=figure, slot=index, height=height)
            if any(q in ahead for q in _moves(position=p, token=token, height=height))))
    return found


def _moves(*, position: int, token: int, height: int) -> tuple[int, ...]:
    """Every position this token may move to from `position`, inside a window of `height` + 1 seats.

    A repeat stays, a step goes exactly one seat, and a LEAP goes two or more -- its size free, which
    is where the re-voicing lives once the reach has said how far the seats themselves may go."""
    if token == 0:
        return (position,) if 0 <= position <= height else ()
    sign = 1 if token > 0 else -1
    reach = range(_LEAP, height + 1) if abs(token) == _LEAP else range(1, _LEAP)
    return tuple(position + sign * step for step in reach if 0 <= position + sign * step <= height)
