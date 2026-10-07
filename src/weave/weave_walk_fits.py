# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The reachable set's figure verdicts MEMOISED on what the law reads (docs/Tier3_Design/fortspinnung/design_fortspinnung.md
S8.13.20 C2). ``weave_walk_reach._figure_fits`` is a pure function of (half bar, seat, figure, next seat, last) and of
the upper notes ``treated_ok`` reads: for each run part, the note sounding at each of the figure's five onsets (its four
quavers and the next seat's) -- its (pitch, onset), the onset fixing the bar ``_untreated`` reads -- and, where that
note lies in the LANDING bar (``fr.bar_index(u.onset) == fr.ep.bars - 1``, exactly ``_untreated``'s test), its own
previous and next pitch in its voice (None each where it has none); None where the part sounds nothing. That CONTEXT is
built once per half bar per ``reachable`` call, before the seat loop, and the verdict is stored on the frame
(``WalkMemo.fits``) under (k, seat, figure, next seat, last, context). The context reads ``sounding``, the first note
of the voice sounding at the onset, as ``treated_ok`` does, so the key holds the very note the law reads.
"""
from collections.abc import Sequence
from fractions import Fraction

from common.domain import Note
from weave.weave_walk_against import sounding
from weave.weave_walk_frame import Frame
from weave.weave_walk_idiom import Figure

_ONSETS: int = 4                # the figure's quavers; the next seat's onset is the fifth


def _read(fr: Frame, uppers: Sequence[Note], voice: int, t: Fraction) -> tuple | None:
    """What ``treated_ok`` reads of *voice* at *t* (module docstring)."""
    u: Note | None = sounding(uppers, voice, t)
    if u is None:
        return None
    if fr.bar_index(u.onset) != fr.ep.bars - 1:
        return u.pitch, u.onset
    own: list[Note] = [m for m in uppers if m.voice == voice]
    prev: Note | None = max((m for m in own if m.onset < u.onset), key=lambda m: m.onset, default=None)
    nxt: Note | None = min((m for m in own if m.onset > u.onset), key=lambda m: m.onset, default=None)
    return u.pitch, u.onset, None if prev is None else prev.pitch, None if nxt is None else nxt.pitch


def upper_context(fr: Frame, k: int, uppers: Sequence[Note]) -> tuple:
    """Half bar *k*'s context: per run part, what the law reads at each of the five onsets (module docstring)."""
    t: Fraction = fr.halves[k]
    onsets: list[Fraction] = [t + i * fr.quaver for i in range(_ONSETS)] + [t + fr.half]
    return tuple(tuple(_read(fr, uppers, v, s) for s in onsets) for v in fr.run_parts)


def memo_key(k: int, seat: int, offs: Figure, nxt: int | None, last: bool, context: tuple) -> tuple:
    """The verdict's key: everything ``_figure_fits`` reads beyond the frame (module docstring)."""
    return k, seat, tuple(offs), nxt, last, context
