# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walk's FIGURES and its REACHABLE SET (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.3 W3, S8.13.10).

``figures_for``: half bar *k*'s connector figures, Bach's own for its (root motion, seat interval) first, then the
pooled order (``weave_walk_idiom``), the first ``FIGURES_TRIED`` of them: all 84 figures Bach wrote twice or more and
the first singletons (177 pooled) -- the width the ear-approved prototype searched (S8.13.14).

``reachable``: C's REACHABLE SET (S8.5.3 item 4) per half bar -- the seat positions from which the episode's end can
still be reached by figures obeying every history-free HARD law (``_figure_fits``: the compass, N4's lawful spelling
inside the figure AND into the next seat, never a repeat -- S8.13.20 C4: until then the join into the next seat was
read for a repeat only, so a seat reached only by an unspelled leap stayed in the set and a plan was admitted that no
lawful walk could start; the treatment against the fixed upper parts -- S8.13.17: the preferences and
costs never empty it), computed backwards once per upper plan. An upper plan with an empty set anywhere the walk sounds
is refused before any walk is tried, and the walk never steps outside it (S8.13.10: the walk had sunk out of reach of
the aim; a landing could leave the bass no consonant arrival). Each figure's verdict is memoised on the frame, keyed on
everything it reads (``weave_walk_fits``, S8.13.20 C2): plans sharing a half bar's heard context share its verdicts.
"""
from collections.abc import Sequence

from common.domain import Note
from weave.weave_walk_against import treated_ok
from weave.weave_walk_contour import spelled_ok
from weave.weave_walk_fits import memo_key, upper_context
from weave.weave_walk_frame import Frame
from weave.weave_walk_idiom import Figure, figure_order
from weave.weave_walk_seat import pitch_of, seats

FIGURES_TRIED: int = 120
_STEP_MAX: int = 2
_CADENTIAL: frozenset[int] = frozenset({5, 7})   # the last quaver approaches the aim by step or a fourth or fifth


def figures_for(fr: Frame, k: int, interval: int) -> list[Figure]:
    """Half bar *k*'s figures toward a seat *interval* steps away (module docstring)."""
    motion: int = (fr.slots[k + 1].root_pc - fr.slots[k].root_pc) % 12 if k + 1 < len(fr.slots) else 0  # lawcheck: L028 a root motion, a pitch-class interval
    return figure_order(fr.idiom, motion, interval)[:FIGURES_TRIED]


def arrives(move: int) -> bool:
    """The walk's last quaver reaches the aim by step or by a fourth or fifth (a cadential bass)."""
    return move != 0 and (move <= _STEP_MAX or move in _CADENTIAL)


def _figure_fits(fr: Frame, k: int, seat: int, offs: Figure, nxt: int | None, last: bool,
                 uppers: Sequence[Note]) -> bool:
    """A figure from *seat* obeys every history-free law (module docstring). *nxt* is the next half bar's seat
    POSITION, reached from the figure's last quaver by N4 as spelled and never by a repeat -- ``hard_ok``'s own join,
    so no seat stays in the set that no lawful figure reaches (S8.13.20 C4) -- or, in the LAST half bar, the aim's
    pitch, never repeated (``hard_ok`` reads no join into the aim: the arrival there is a preference)."""
    t = fr.halves[k]
    pos: list[int] = [seat] + [seat + o for o in offs]
    pitches: list[int] = [pitch_of(fr, p, t + i * fr.quaver) for i, p in enumerate(pos)]
    lo, hi = fr.cx.compass[fr.foundation]
    if any(not lo <= p <= hi for p in pitches) or any(
            a == b or not spelled_ok(pb - pa, abs(b - a)) for pa, pb, a, b in zip(pos, pos[1:], pitches, pitches[1:])):
        return False
    line: list[Note] = [Note(pitch=p, onset=t + i * fr.quaver, duration=fr.quaver, voice=fr.foundation, degree=1)
                        for i, p in enumerate(pitches)]
    if nxt is None:
        return treated_ok(fr, line, uppers)
    if last:
        return nxt != pitches[-1] and treated_ok(fr, line, uppers)
    arrive: int = pitch_of(fr, nxt, t + fr.half)
    if arrive == pitches[-1] or not spelled_ok(nxt - pos[-1], abs(arrive - pitches[-1])):
        return False
    line.append(Note(pitch=arrive, onset=t + fr.half, duration=fr.quaver, voice=fr.foundation, degree=1))
    return treated_ok(fr, line, uppers)


def reachable(fr: Frame, uppers: Sequence[Note], through: int | None = None) -> dict[int, set[int]]:
    """Per half bar, the seat positions from which the episode's end is reachable (module docstring). *through* an
    episode bar: the PREFIX's set instead -- reaching that bar's end, every seat on the next bar's line open (the
    backjump's check, ``weave_walk_plans``; a relaxation of the full set, as sharp inside the prefix)."""
    episode_end: bool = through is None
    last_k: int = len(fr.halves) - 1 if episode_end else max(k for k, t in enumerate(fr.halves)
                                                              if fr.bar_index(t) == through)
    aim: int | None = fr.aim.get(fr.foundation) if not fr.own_entry_next else None
    out: dict[int, set[int]] = {} if episode_end else {last_k + 1: {pos for _m, pos in seats(fr, last_k + 1)}}
    for k in range(last_k, -1, -1):
        keep: set[int] = set()
        context: tuple = upper_context(fr, k, uppers)       # once per half bar, before the seat loop (S8.13.20 C2)
        for s in {pos for _m, pos in seats(fr, k)}:
            if k == last_k and episode_end:
                if any(_fits(fr, k, s, o, aim, True, uppers, context) for o in figures_for(fr, k, 0)):
                    keep.add(s)
                continue
            if any(any(_fits(fr, k, s, o, n, False, uppers, context)
                       for o in figures_for(fr, k, n - s)) for n in out[k + 1]):
                keep.add(s)
        out[k] = keep
    return out


def _fits(fr: Frame, k: int, seat: int, offs: Figure, nxt: int | None, last: bool, uppers: Sequence[Note],
          context: tuple) -> bool:
    """``_figure_fits`` memoised on the frame, keyed on everything it reads (``weave_walk_fits``, S8.13.20 C2)."""
    key: tuple = memo_key(k, seat, offs, nxt, last, context)
    got: bool | None = fr.memo.fits.get(key)
    if got is None:
        got = fr.memo.fits[key] = _figure_fits(fr, k, seat, offs, nxt, last, uppers)
    return got
