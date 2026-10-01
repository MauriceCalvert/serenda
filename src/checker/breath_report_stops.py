"""The INTERRUPTIONS of a piece's motion, which the breath report measures its stretches between (`checker.
breath_report`; the ceiling census's any8, `output/nvoice_parts/br/ceiling/ours.md` "What was measured"):

- a RUNNER REST of a quaver or more: a gap in the sounding of the voice that runs the bar the rest starts in -- the
  plan's runner where it seats one, else the voice attacking most in that bar (the lowest on a tie). A shorter drop is
  articulation, not a breath;
- a GENERAL HOLD: no voice attacks for at least one felt beat, the motion STOPPED -- the gap at least twice the lower
  median composite inter-onset interval of the felt beat before it (else the gap just before), so a passage merely
  moving in the beat value holds nowhere; the opening gap is never a hold;
- an ARTICULATED ARRIVAL (`checker.breath_report_arrival`).

Each is an interval [start, end) in whole notes from the piece's start; the union is returned merged, in time order.
"""
from bisect import bisect_left
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from fractions import Fraction

from checker.breath_report_arrival import Sounding, articulated_arrivals
from theory.metre import bar_length

# A runner rest interrupts from a quaver up (the census's a8).
_RUNNER_REST: Fraction = Fraction(1, 8)
# A general hold's gap is at least this many times the beat's composite inter-onset interval: the motion stopped.
_HOLD_TO_MOTION: int = 2

Interval = tuple[Fraction, Fraction]


def interruptions(*, surface: Mapping[int, Sequence[Sounding]], metre: tuple[int, int], felt: Fraction,
                  runner_by_bar: Mapping[int, int] | None) -> list[Interval]:
    """Every interruption of *surface*'s motion, merged, in time order. *runner_by_bar* is the plan's runner per bar
    (None, or a bar it omits: the voice attacking most in that bar runs it)."""
    bl = bar_length(metre=metre)
    counts = Counter((int(o // bl) + 1, v) for v, notes in surface.items() for o, _d, _p in notes)
    ranked = sorted(counts.items(), key=lambda kv: (kv[0][0], -kv[1], kv[0][1]))
    runners = {bar: voice for (bar, voice), _n in reversed(ranked)} | dict(runner_by_bar or {})
    return _merge([*_runner_rests(surface=surface, bl=bl, runners=runners), *_general_holds(surface=surface, felt=felt),
                  *articulated_arrivals(surface=surface, metre=metre, felt=felt)])


def _runner_rests(*, surface: Mapping[int, Sequence[Sounding]], bl: Fraction,
                  runners: Mapping[int, int]) -> list[Interval]:
    """Every rest of a quaver or more in the voice running the bar it starts in: [its release, its next attack)."""
    out: list[Interval] = []
    for voice, notes in surface.items():
        cover = _merge((o, o + d) for o, d, _p in notes)
        out += [(hi, nxt) for (_lo, hi), (nxt, _hi) in zip(cover, cover[1:])
                if nxt - hi >= _RUNNER_REST and runners.get(int(hi // bl) + 1) == voice]
    return out


def _general_holds(*, surface: Mapping[int, Sequence[Sounding]], felt: Fraction) -> list[Interval]:
    """Every gap of at least a felt beat with no attack where the motion stopped: [the last attack, the next)."""
    onsets = sorted({o for notes in surface.values() for o, _d, _p in notes})
    iois = [b - a for a, b in zip(onsets, onsets[1:])]
    out: list[Interval] = []
    for i, gap in enumerate(iois):
        context = sorted(iois[bisect_left(onsets, onsets[i] - felt):i]) or iois[max(i - 1, 0):i]
        if gap >= felt and context and gap >= _HOLD_TO_MOTION * context[(len(context) - 1) // 2]:
            out.append((onsets[i], onsets[i + 1]))
    return out


def _merge(intervals: Iterable[Interval]) -> list[Interval]:
    """*intervals* as a union of disjoint intervals in time order (touching ones joined)."""
    out: list[Interval] = []
    for lo, hi in sorted(intervals):
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
            continue
        out.append((lo, hi))
    return out
