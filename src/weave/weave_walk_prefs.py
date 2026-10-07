# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walk's PREFERENCES (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.17-S8.13.18, his rulings
2026-10-07): the laws that were hard and are now RANKED -- each breach one unit, below every cost (the order is
lexicographic: cost, then preferences, then the rank).

N1 (one step-step turn a bar, none in consecutive half bars) and the circle (the same, and none in a figure that laps,
S8.13.3 M1) from ``weave_walk_contour``; N2 (``aba_breaches``); R6 and GS1-GS4 (``weave_walk_somewhere``). N3 (a leap
every bar) is DELETED by his ruling. ``added`` counts only the breaches NEW notes add: the line before them was charged
when it was new. ``half_breaches`` is a half bar's count for the search, with SPACING (a seat a fourth below the
uppers, hard until S8.13.17) and the cadential arrival into the aim.
"""
from collections.abc import Sequence

from common.domain import Note
from weave.weave_walk_against import lowest_upper
from weave.weave_walk_contour import aba_breaches, circles, step_turns
from weave.weave_walk_frame import Frame
from weave.weave_walk_seat import BassNote
from weave.weave_walk_somewhere import gs1_r6, gs2, gs3, gs4, half_of, spread

_FOURTH: int = 5                # semitones: SPACING, a seat a fourth or more below the lowest upper note


def breaches(fr: Frame, line: Sequence[BassNote], lapped_from: int | None = None) -> int:
    """Every preference breach over *line*; *lapped_from* the index where a lapped figure starts (no circle in it)."""
    pos: list[int] = [n.pos for n in line]
    rings: list[int] = circles([n.pitch for n in line])
    out: int = spread(fr, line, step_turns(pos)) + spread(fr, line, rings) + aba_breaches(pos)
    out += gs1_r6(fr, line) + gs2(fr, line) + gs3(fr, line) + gs4(fr, line)
    if lapped_from is None:
        return out
    return out + sum(1 for i in rings if half_of(fr, line[i]) == half_of(fr, line[lapped_from]))


def added(fr: Frame, line: Sequence[BassNote], new: Sequence[BassNote], lapped_from: int | None) -> int:
    """The breaches *new* adds after *line* (module docstring); *lapped_from* the index in ``line + new`` where a
    lapped figure starts. The walk's line ends on its PENDING arrival (the next seat its last half bar chose), so each
    breach is charged once, at the half bar whose choice made it."""
    got: int = breaches(fr, list(line) + list(new), lapped_from) - breaches(fr, line)
    assert got >= 0, f"walk notes at {new[0].onset}: appending removed a breach -- a preference reads the future"
    return got


def _spaced(note: BassNote, uppers: Sequence[Note]) -> bool:
    """SPACING (S8.13.3 W1): the seat a fourth or more below the lowest upper note sounding at it."""
    low: int | None = lowest_upper(uppers, note.onset)
    return low is None or note.pitch <= low - _FOURTH


def half_breaches(fr: Frame, bass: Sequence[BassNote], lead: Sequence[BassNote], notes: list[BassNote],
                  tail: list[BassNote], pending: bool, lapped: bool, uppers: Sequence[Note], arriving: bool) -> int:
    """The preference breaches a half bar adds (``added``), with SPACING at the seats it brings and, in the last half
    bar, the cadential arrival into the aim (S8.13.4). The line ends on its pending arrival: a *pending* seat (the
    previous half bar's arrival, charged there) is line, not new, and this half bar's own arrival (*tail*) is new -- so
    an arrival's breach (GS1's recurrence, its spacing) is charged where it is chosen. The first walking half bar's
    lead-in and seat were never charged: they are new."""
    line: list[BassNote] = list(bass) + (notes[:1] if pending else [])
    new: list[BassNote] = (notes[1:] if pending else list(lead) + notes) + tail
    seats: list[BassNote] = ([] if pending else notes[:1]) + tail
    seat_at: int = len(bass) + (0 if pending else len(lead))
    return added(fr, line, new, seat_at if lapped else None) + sum(1 for s in seats if not _spaced(s, uppers)) + int(
        not arriving)
