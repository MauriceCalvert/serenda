# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walk's PREFERENCES (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.17-S8.13.18, his rulings
2026-10-07): the laws that were hard and are now RANKED -- each breach one unit, below every cost (the order is
lexicographic: cost, then preferences, then the rank).

N1 (one step-step turn a bar, none in consecutive half bars) and the circle (the same, and none in a figure that laps,
S8.13.3 M1) from ``weave_walk_contour``; N2 (``aba_breaches``); R6 and GS1-GS4 (``weave_walk_somewhere``). N3 (a leap
every bar) is DELETED by his ruling. ``added`` counts only the breaches NEW notes add: the line before them was charged
when it was new. ``half_breaches`` is a half bar's count for the search, with SPACING (a seat a fourth below the
uppers, hard until S8.13.17) and the cadential arrival into the aim -- read over the line's SUFFIX, the part every law's
reach can touch, its own count taken once per half bar (``base_of``, S8.13.20 C1): a constant cost a candidate, not the
whole walk's.
"""
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction

from common.domain import Note
from weave.weave_walk_against import lowest_upper
from weave.weave_walk_contour import aba_breaches, circles, step_turns
from weave.weave_walk_frame import Frame
from weave.weave_walk_seat import BassNote
from weave.weave_walk_somewhere import gs1_r6, gs2, gs3, gs4, half_of, spread

_FOURTH: int = 5                # semitones: SPACING, a seat a fourth or more below the lowest upper note
_BARS_BACK: int = 2             # the suffix starts at the bar line this many bars before the first new note (C1)
_FLOOR: int = 8                 # and carries at least this many notes of the line (C1)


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


@dataclass(frozen=True)
class Base:
    """One ``half_options`` call's INVARIANT part of the count (S8.13.20 C1): the SUFFIX of the line before the new notes
    that every breach a new note can make reads (``base_of``), its own count, the call's lead-in and whether its seat is
    pending, the seat's index in the suffix plus the new notes, and SPACING's lowest upper note at the seat's and the
    arrival's onsets (the same for every candidate of the call)."""
    line: tuple[BassNote, ...]
    lead: tuple[BassNote, ...]
    pending: bool
    seat_at: int
    count: int
    lows: Mapping[Fraction, int | None]


def base_of(fr: Frame, k: int, bass: Sequence[BassNote], lead: Sequence[BassNote], seat: BassNote, pending: bool,
            uppers: Sequence[Note]) -> Base:
    """Half bar *k*'s base (``Base``). The SUFFIX: every note from the bar line ``_BARS_BACK`` bars before the first
    NEW note (the lead-in's first, else the seat, else the quaver after a pending seat), extended back to at least
    ``_FLOOR`` notes, and always carrying the foundation's note before the walk (the line's first, where it ends before
    the walk) -- every preference law's reach (a half bar, a bar, two adjacent; the previous PRESENT half bar, which at
    the walk's start is that note's), bar-aligned so no bar straddles the cut. A breach touching no new note counts the
    same in both reads and cancels, so ``added`` over the suffix is ``added`` over the line."""
    line: list[BassNote] = list(bass) + ([seat] if pending else [])
    first: Fraction = lead[0].onset if lead else seat.onset + (fr.quaver if pending else 0)
    cut_t: Fraction = (fr.ep.start_bar - 1 + fr.bar_index(first) - _BARS_BACK) * fr.bar
    cut: int = max(0, min(next((i for i, n in enumerate(line) if n.onset >= cut_t), len(line)), len(line) - _FLOOR))
    head: list[BassNote] = line[:1] if cut > 0 and line[0].onset < fr.free_at[fr.foundation] else []
    suffix: tuple[BassNote, ...] = tuple(head + line[cut:])
    lows = {t: lowest_upper(uppers, t) for t in (seat.onset, seat.onset + fr.half)}
    return Base(line=suffix, lead=tuple(lead), pending=pending, seat_at=len(suffix) - (1 if pending else -len(lead)),
                count=breaches(fr, suffix), lows=lows)


def _spaced(note: BassNote, low: int | None) -> bool:
    """SPACING (S8.13.3 W1): the seat a fourth or more below the lowest upper note sounding at it (*low*)."""
    return low is None or note.pitch <= low - _FOURTH


def half_breaches(fr: Frame, base: Base, notes: list[BassNote], tail: list[BassNote], lapped: bool,
                  arriving: bool) -> int:
    """The preference breaches a half bar adds (``added``, read over the call's suffix, ``Base``), with SPACING at the
    seats it brings and, in the last half bar, the cadential arrival into the aim (S8.13.4). The line ends on its
    pending arrival: a pending seat (the previous half bar's arrival, charged there) is line, not new, and this half
    bar's own arrival (*tail*) is new -- so an arrival's breach (GS1's recurrence, its spacing) is charged where it is
    chosen. The first walking half bar's lead-in and seat were never charged: they are new."""
    new: list[BassNote] = (notes[1:] if base.pending else list(base.lead) + notes) + tail
    seats: list[BassNote] = ([] if base.pending else notes[:1]) + tail
    got: int = breaches(fr, list(base.line) + new, base.seat_at if lapped else None) - base.count
    assert got >= 0, f"walk notes at {new[0].onset}: appending removed a breach -- a preference reads the future"
    return got + sum(1 for s in seats if not _spaced(s, base.lows[s.onset])) + int(not arriving)
