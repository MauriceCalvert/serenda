# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walk's CONTENTS by half bar -- pass 1's alphabet (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.14.3).

A CONTENT of walking half bar k is its seat (the planned chord's root or third, ``weave_walk_seat.seats``), a figure of
three connector quavers (Bach's mined order, ``weave_walk_reach.figures_for``) and the next half bar's seat, sounded
as its ARRIVAL -- in the last half bar no next seat, the figure arriving at the AIM; before the foundation's own entry
its breath (the seat and one quaver). At the first walking half bar the LEAD-IN (``weave_walk_half.lead_in``, from
above or below) is part of the content. A content exists only where every walk law that reads no upper part holds
(S8.14.2 HARD): the compass; N4 -- a step or a consonant leap within an octave as spelled, nothing repeated -- inside
the figure, into the next seat, and at the first half bar from the foundation's own last note through the lead-in; and
in the last half bar the figure never repeats the aim. Each content carries its notes (lead-in, figure, arrival), its
seat member and its figure's index in Bach's order (the rank reads both).
"""
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

from common.ticks import of_ticks

from weave.weave_walk_contour import spelled_ok
from weave.weave_walk_frame import Frame
from weave.weave_walk_half import arrival, lead_in
from weave.weave_walk_idiom import Figure
from weave.weave_walk_reach import figures_for
from weave.weave_walk_seat import BassNote, pitch_of, seats

_BREATH_NOTES: int = 2          # before its own entry the foundation plays seat and one quaver, then rests (W5)


@dataclass(frozen=True)
class Content:
    k: int                              # the half bar (index into ``fr.halves``)
    seat: int                           # the seat's diatonic position
    member: str                         # "root" or "third"
    offs: Figure
    order: int                          # the figure's index in Bach's order for its key
    nxt: int | None                     # the next half bar's seat position; None in the last half bar
    lead: tuple[BassNote, ...]          # the lead-in before the seat (the first walking half bar only)
    notes: tuple[BassNote, ...]         # the seat and its connector quavers (two at a breath)
    arrival: tuple[BassNote, ...]       # the next seat as this half bar's last onset (empty in the last half bar)

    @property
    def line(self) -> tuple[BassNote, ...]:
        """Every note the content sounds, its arrival included."""
        return self.lead + self.notes + self.arrival


def joined(line: Sequence[BassNote]) -> bool:
    """N4 on every join of *line*: a step or a consonant leap within an octave as spelled, nothing repeated."""
    return all(a.pitch != b.pitch and spelled_ok(b.pos - a.pos, abs(b.pitch - a.pitch)) for a, b in zip(line, line[1:]))


def walking(fr: Frame) -> list[int]:
    """The half bars the walk sounds in: from the first whose line lies at or after the foundation's own end."""
    return [k for k, t in enumerate(fr.halves) if t >= fr.free_at[fr.foundation]]


def _figure(fr: Frame, k: int, seat: int, offs: Figure, breath: bool) -> tuple[BassNote, ...]:
    t, q = fr.halves[k].ticks, fr.quaver.ticks
    pos: list[int] = [seat] + [seat + o for o in offs]
    notes = [BassNote(p, pitch_of(fr, p, of_ticks(t + i * q)), of_ticks(t + i * q), fr.quaver) for i, p in enumerate(pos)]
    return tuple(notes[:_BREATH_NOTES] if breath else notes)


def contents(fr: Frame, k: int, before: Sequence[BassNote], first: bool) -> list[Content]:
    """Half bar *k*'s contents (module docstring), in enumeration order (seat members, seats upward, next seats,
    Bach's figure order); *before* the foundation's note before the walk (or nothing), read at the *first* walking
    half bar only."""
    last: bool = k == len(fr.halves) - 1
    breath: bool = last and fr.own_entry_next
    aim: int | None = None if breath else fr.aim.get(fr.foundation)
    lo, hi = fr.cx.compass[fr.foundation]
    nexts: list[tuple[str, int | None]] = [("aim", None)] if last else seats(fr, k + 1)
    out: list[Content] = []
    for member, seat in seats(fr, k):
        leads: list[list[BassNote]] = lead_in(fr, k, seat) if first else [[]]
        for _m, nxt in nexts:
            tail: tuple[BassNote, ...] = tuple(arrival(fr, k, nxt))
            for order, offs in enumerate(figures_for(fr, k, 0 if nxt is None else nxt - seat)):
                notes = _figure(fr, k, seat, offs, breath)
                if any(not lo <= n.pitch <= hi for n in notes) or not joined(notes + tail):
                    continue
                if aim is not None and notes[-1].pitch == aim:
                    continue
                for li in leads:   # the note before the walk joins its FIRST half bar only: the walk's DP joins the rest
                    if not first or joined(list(before[-1:]) + li + [notes[0]]):
                        out.append(Content(k, seat, member, offs, order, nxt, tuple(li), notes, tail))
    return out
