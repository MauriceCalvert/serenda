# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walk's PREFERENCES as transition terms of pass 1 (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.14.4):
the walk's preference laws (N1, N2, the circle, R6, GS1-GS4; each breach one unit; ``whole_line``) charged where the content
that completes them is chosen, so their sum over a walk is the walk's count.

An EVENT (a step-step turn, a circle, an octave leap; ``weave_walk_contour``, ``weave_walk_somewhere.gs4``) is detected
at the transition whose content holds the note CLOSING it -- the last note it reads -- and belongs to the half bar of
the note the law names (``spread``'s reading). A content's new notes are its connector quavers and its arrival (its
seat was the previous content's arrival); each law reaches at most four notes back, inside the previous content. The
once-a-bar, never-in-consecutive-half-bars count (``spread``) is kept per law in a running SUMMARY -- the last
finalised half bar, its counts, its bar and the bar's counts so far -- the DP state's second half: a half bar's count
is final once the content after its seat is chosen (its seat's events close there), and its arrival's events wait in
the next half bar's count. N2 is charged on each four-note window it closes; GS1 on a half bar with its arrival, R6 on
two consecutive half bars, GS2 on two bar seats a bar apart, GS3 on two half bars under one held chord -- each where
its last note is chosen. The first content (no predecessor) reads the foundation's note before the walk and its
lead-in with the laws' own whole-line readers.
"""
from collections.abc import Sequence
from dataclasses import dataclass

from weave.weave_walk_contour import aba_breaches, circles, step_turns
from weave.weave_walk_frame import Frame
from weave.weave_walk_seat import BassNote
from weave.weave_walk_somewhere import gs1_r6, gs2, gs3, gs4, half_of, spread

_LAWS: int = 3                  # turns, circles, octave leaps -- the ``spread`` laws
_OCTAVE: int = 12
_N2_REACH: int = 3              # N2's window: four notes, three before the closing one
Counts = tuple[int, ...]


@dataclass(frozen=True)
class Run:
    """The spread laws' running summary: the last finalised half bar, its counts, its bar, the bar's counts so far."""
    half: int
    counts: Counts
    bar: int
    in_bar: Counts


def detected(fr: Frame, line: Sequence[BassNote], new_from: int) -> dict[int, list[int]]:
    """The spread laws' events closing at or after index *new_from* of *line*, counted per half bar."""
    pos, pitches = [n.pos for n in line], [n.pitch for n in line]
    out: dict[int, list[int]] = {}
    marks = [(0, t) for t in step_turns(pos) if t + 1 >= new_from] + [(1, j) for j in circles(pitches) if j >= new_from]
    marks += [(2, i) for i in range(max(1, new_from), len(line)) if abs(pitches[i] - pitches[i - 1]) == _OCTAVE]
    for law, i in marks:
        out.setdefault(half_of(fr, line[i]), [0] * _LAWS)[law] += 1
    return out


def spread_charge(fr: Frame, run: Run | None, halves: Sequence[tuple[int, Counts]]) -> tuple[int, Run | None]:
    """The spread laws' breaches as *halves* (each with its counts, in order) are finalised after *run*."""
    charge: int = 0
    for h, n in halves:
        bar: int = fr.bar_index(fr.halves[0] + h * fr.half)
        same: bool = run is not None and run.bar == bar
        adjacent: bool = run is not None and run.half == h - 1
        in_bar: list[int] = []
        for i in range(_LAWS):
            had: int = run.in_bar[i] if same and run is not None else 0
            charge += int(adjacent and run is not None and run.counts[i] > 0 and n[i] > 0)
            charge += max(0, had + n[i] - 1) - max(0, had - 1)
            in_bar.append(had + n[i])
        run = Run(h, tuple(n), bar, tuple(in_bar))
    return charge, run


def n2(line: Sequence[BassNote], new_from: int) -> int:
    """N2's breaches on the four-note windows closing at or after *new_from*."""
    return aba_breaches([n.pos for n in line][max(0, new_from - _N2_REACH):])


def gs3_pair(fr: Frame, line: Sequence[BassNote], k: int) -> int:
    """GS3 on half bars k-1 and k (``weave_walk_somewhere.gs3``'s reading of one pair)."""
    if k < 1 or fr.slots[k].chord_pcs != fr.slots[k - 1].chord_pcs:
        return 0
    span: list[int] = [n.pitch for n in line if fr.halves[k - 1] <= n.onset <= fr.halves[k] + fr.half]
    ivs: list[int] = [b - a for a, b in zip(span, span[1:])]
    return int(len(span) >= 3 and any(i > 0 for i in ivs) and any(i < 0 for i in ivs))


def first_other(fr: Frame, line: Sequence[BassNote], k: int) -> int:
    """GS1, R6, GS2 and GS3 over the first content's whole *line* (the note before the walk, the lead-in, the seat,
    the figure, the arrival); GS3 only on the pairs that end at half bar *k* or before (a later pair is charged
    whole by the next content)."""
    return gs1_r6(fr, line) + gs2(fr, line) + sum(gs3_pair(fr, line, j) for j in range(1, k + 1))


def whole_line(fr: Frame, line: Sequence[BassNote]) -> int:
    """Every preference breach over a whole walk *line*, read at once: the SPECIFICATION the transitions charge in
    pieces (``weave_ep_trans``, held equal to it by ``tests/weave_ep_walk_test.py``) -- the spread laws (N1's
    turns, the circles, GS4's octave leaps), N2, GS1 with R6, GS2, GS3."""
    pos: list[int] = [n.pos for n in line]
    out: int = spread(fr, line, step_turns(pos)) + spread(fr, line, circles([n.pitch for n in line])) + aba_breaches(pos)
    return out + gs1_r6(fr, line) + gs2(fr, line) + gs3(fr, line) + gs4(fr, line)

