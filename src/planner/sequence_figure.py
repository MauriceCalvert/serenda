# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""A capriccio body link's FIGURE as its chain's MODEL makes it (docs/Tier3_Design/toccata/toccata_implement.md S4d; the
chains are drawn by `planner.sequence_link_variation`, split from it under M008).

A model is the figure's own notes changed: its varied strikes moved, each to the nearest other pitch the figure strikes
in that half bar (never a neighbour's: no repeat is made); its busiest half bar THINNED (every other single attack
kept, each held to the next); its pitches TURNED back inside each half bar (the rhythm kept). Each keeps every half
bar's chord. A stacked attack (two notes at one onset) is never changed.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain_chordal import Line


@dataclass(frozen=True)
class Model:
    """A link's figure as its chain has made it: turned back, thinned, the varied strikes (strikes, at the join), and
    whether the link is an excursion away from it."""
    turned: bool = False
    thin: bool = False
    varied: tuple[tuple[int, bool], ...] = ()
    away: bool = False


def _single(line: Line) -> list[int]:
    """The indices of *line*'s attacks that strike one note."""
    onsets: list[Fraction] = [o for o, _d, _m in line]
    return [i for i, o in enumerate(onsets) if onsets.count(o) == 1]


def chosen(line: Line, strikes: int, join: bool) -> set[int]:
    """The *strikes* single attacks a varied model moves: the last ones (the join), else the middle ones; never the
    first (the link's start, which the join before it aims at)."""
    single: list[int] = [i for i in _single(line) if i]
    if not single:
        return set()
    first: int = max(0, len(single) - strikes) if join else max(0, (len(single) - strikes) // 2)
    return set(single[first:first + strikes])


def moved(line: Line, recipe: set[int], start: Fraction, half: Fraction) -> Line:
    """*line* with each attack of *recipe* moved to the nearest other pitch the line strikes in its half bar (never a
    neighbour's, so no repeat is made)."""
    notes: list[tuple[Fraction, Fraction, int]] = list(line)
    for i in sorted(r for r in recipe if 0 < r < len(notes)):
        o, d, m = notes[i]
        within: set[int] = {p for q, _v, p in line if (q - start) // half == (o - start) // half}
        beside: set[int] = {m, notes[i - 1][2]} | ({notes[i + 1][2]} if i + 1 < len(notes) else set())
        others: list[int] = sorted(within - beside, key=lambda p: (abs(p - m), p))
        notes[i] = (o, d, others[0] if others else m)
    return tuple(notes)


def _halves(line: Line, start: Fraction, half: Fraction) -> dict[int, list[int]]:
    """*line*'s single attacks by the half bar they sound in."""
    out: dict[int, list[int]] = {}
    for i in _single(line):
        out.setdefault(int((line[i][0] - start) // half), []).append(i)
    return out


def turned(line: Line, start: Fraction, half: Fraction) -> Line:
    """*line* with its single attacks' pitches backwards inside each half bar, the rhythm kept."""
    notes: list[tuple[Fraction, Fraction, int]] = list(line)
    for idx in _halves(line, start, half).values():
        for i, p in zip(idx, [notes[j][2] for j in reversed(idx)]):
            notes[i] = (notes[i][0], notes[i][1], p)
    return tuple(notes)


def thinned(line: Line, start: Fraction, half: Fraction) -> Line:
    """*line* with its busiest half bar's single attacks thinned: every other one kept (the first kept), each kept
    note held to the next kept one, the last to where the half's last note ended."""
    halves: dict[int, list[int]] = _halves(line, start, half)
    if not halves:
        return line
    idx: list[int] = max(halves.values(), key=len)
    kept: list[int] = idx[::2]
    ends: list[Fraction] = [line[k][0] for k in kept[1:]] + [line[idx[-1]][0] + line[idx[-1]][1]]
    held: dict[int, tuple[Fraction, Fraction, int]] = {k: (line[k][0], e - line[k][0], line[k][2])
                                                       for k, e in zip(kept, ends)}
    dropped: set[int] = set(idx[1::2])
    return tuple(held.get(i, n) for i, n in enumerate(line) if i not in dropped)


def realised(line: Line, model: Model, start: Fraction, half: Fraction) -> Line:
    """The figure *line* as *model* makes it: its varied strikes moved, then thinned, then turned."""
    recipe: set[int] = set().union(*(chosen(line, s, j) for s, j in model.varied)) if model.varied else set()
    out: Line = moved(line, recipe, start, half)
    out = thinned(out, start, half) if model.thin else out
    return turned(out, start, half) if model.turned else out
