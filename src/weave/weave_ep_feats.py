# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""What pass 2's BAR-LINE terms read of a node, the walk fixed (docs/Tier3_Design/fortspinnung/design_fortspinnung.md
S8.14.3 pass 2, fold X4), as small hashable KEYS, so each term is evaluated once per distinct (tail, head) pair.

Per voice pair of the bar -- the two run parts, each run part with the walk -- the TAIL: the pitches at the pair's last
common vertical (the last attack of either where both sound, D013's reading, ``verticals_for_pair``), at the last beat
point and at the last subdivision point (W4's and the metric class's grids), each None where a voice is silent; and the
HEAD: the pair's pitches at the bar's first instant. Per run part: R7's OPEN beats (a beat whose sounding note is the
line's last, ``harmony_inside``) and the FIRST note, which resolves the previous bar's; the first and last pitch (the
join). A resting part (the landing's) has neither.
"""
from bisect import bisect_right
from collections.abc import Sequence
from dataclasses import dataclass

from common.domain import Note
from common.ticks import TICKS_KEY, Ticks
from theory.metre_beats import subdivision_length
from weave.weave_ep_nodes import Node, bar_span
from weave.weave_walk_frame import Frame

Tail = tuple[int | None, ...]
Head = tuple[int | None, int | None]


def pitch_at(line: Sequence[Note], t: Ticks) -> int | None:
    """The pitch of *line* sounding at *t*, or None: a bisection on raw ticks."""
    tt: int = t.ticks
    i: int = bisect_right([n.onset.ticks for n in line], tt) - 1
    return line[i].pitch if i >= 0 and tt < line[i].onset.ticks + line[i].duration.ticks else None


def tail(a: Sequence[Note], b: Sequence[Note], lo: Ticks, hi: Ticks, beat: Ticks, sub: Ticks) -> Tail:
    lo_t, hi_t = lo.ticks, hi.ticks
    both: list[Ticks] = [t for t in sorted({n.onset for n in list(a) + list(b) if lo_t <= n.onset.ticks < hi_t},
                                           key=TICKS_KEY, reverse=True)
                         if pitch_at(a, t) is not None and pitch_at(b, t) is not None]
    last: Ticks | None = both[0] if both else None
    pts: list[Ticks | None] = [last, hi - beat, hi - sub]
    return tuple(x for t in pts for x in ((None, None) if t is None else (pitch_at(a, t), pitch_at(b, t))))


@dataclass(frozen=True)
class Feats:
    tails: tuple[Tail, ...]                      # per voice pair: (run 0, run 1), (run 0, walk), (run 1, walk)
    heads: tuple[Head, ...]
    opens: tuple[tuple[int, int, Ticks], ...]        # (part index, pitch, beat) of R7's open beats
    firsts: tuple[tuple[int, Ticks] | None, ...]     # per run part: its first note (pitch, onset)
    lasts: tuple[int | None, ...]                     # per run part: its last pitch


def feats(fr: Frame, node: Node, walk: Sequence[Note]) -> Feats:
    """*node*'s bar-line keys under the fixed *walk* (the foundation's notes, onset order) -- module docstring."""
    lo, hi = bar_span(fr, node.bar)
    beat, sub = fr.beat, subdivision_length(metre=fr.cx.metre)
    lines: list[list[Note]] = [sorted((n for n in node.notes if n.voice == v), key=lambda n: n.onset.ticks)
                               for v in fr.run_parts]
    w: list[Note] = [n for n in walk if n.onset.ticks < hi.ticks and n.onset.ticks + n.duration.ticks > lo.ticks]
    pairs: list[tuple[list[Note], list[Note]]] = [(lines[0], lines[1]), (lines[0], w), (lines[1], w)]
    index: dict[int, int] = {v: i for i, v in enumerate(fr.run_parts)}
    return Feats(
        tails=tuple(tail(a, b, lo, hi, beat, sub) for a, b in pairs),
        heads=tuple((pitch_at(a, lo), pitch_at(b, lo)) for a, b in pairs),
        opens=tuple((index[v], n.pitch, t) for v, t, n in node.open_beats),
        firsts=tuple((line[0].pitch, line[0].onset) if line else None for line in lines),
        lasts=tuple(line[-1].pitch if line else None for line in lines))
