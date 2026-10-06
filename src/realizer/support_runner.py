"""The RUNNER over a struck support (docs/Tier3_Design/toccata.md S6d.3, S6d.6): its notes, planned slot by slot --
the line half of `realizer.realize_support` (split out at the M008 gate).

The runner runs the span in the plan's one note value. Each slot's first note is a chord tone of the slot; the slot's
other notes walk by step into the NEXT slot's first note (`step_paths.step_paths`), through the slot's SCALE
(`line_steps.scale_positions`: its raised naturals, and no augmented second over a raised seventh). The next first
note is the chord tone about HALF the slot's moves away -- the other half spent in a turn -- rising through the
span's first half and falling through its second (the line's DIRECTION, an arch), and each slot draws a contour other
than the slot before it. Every note sounds inside its strike's WINDOW (`SupportPlan.window`): above the support's
sounding top by the drawn smallest gap, and within the population's largest, in the runner hand's range and under
its planning ceiling. The first note never doubles a lone bass. The last slot runs toward its window's middle, where
the plan seats the close. A slot refuses a path that makes a parallel fifth or octave with the bass on any pair the
checker reads into the next strike, or that ends on the natural of a pitch class the next strike raises (a false
relation) unless it steps straight into it.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from common.domain_support import SupportPlan
from realizer.line_steps import sounding
from realizer.support_paths import candidates, last_run, no_false_relation, path_ok, scale_ways
from register.skeleton import PosMidi, key_pos_midi
from theory.grid_harmony import slot_at
from theory.metre import bar_length, beat_length
from theory.metre_beats import subdivision_length

_PITCH_CLASSES: int = 12
_PERFECT: frozenset[int] = frozenset({0, 7})      # unison/octave and fifth, as pitch-class intervals


def parallel_perfect(a0: int, a1: int, b0: int, b1: int) -> bool:
    """A parallel perfect: both voices move and both intervals are the same perfect class."""
    i0, i1 = (a0 - b0) % _PITCH_CLASSES, (a1 - b1) % _PITCH_CLASSES  # lawcheck: L028 interval class
    return a0 != a1 and b0 != b1 and i0 == i1 and i0 in _PERFECT


def runner_onsets(*, plan: SupportPlan, start: Fraction, bar: Fraction) -> list[tuple[Fraction, Fraction]]:
    """(onset, value) of every runner note: each bar in its planned value."""
    out: list[tuple[Fraction, Fraction]] = []
    for b, value in enumerate(plan.values):
        count: Fraction = bar / value
        assert count.denominator == 1, f"support {plan.draw.witness}: value {value} does not tile a bar of {bar}"
        out.extend((start + b * bar + j * value, value) for j in range(int(count)))
    return out


def _by_strike(*, plan: SupportPlan, onsets: list[tuple[Fraction, Fraction]]) -> list[list[tuple[Fraction, Fraction]]]:
    groups: list[list[tuple[Fraction, Fraction]]] = [[] for _ in plan.strikes]
    for onset, value in onsets:
        k: int = max(i for i, s in enumerate(plan.strikes) if s.onset <= onset)
        groups[k].append((onset, value))
    return groups


@dataclass(frozen=True)
class _Slots:
    """The runner's span, slot by slot: its frame, each strike's runner onsets, slot and window, and the metric
    distances the checker reads parallels across."""
    plan: SupportPlan
    pm: PosMidi
    groups: list[list[tuple[Fraction, Fraction]]]
    slots: list[HarmonicSlot]
    windows: list[tuple[int, int]]
    sub: Fraction
    beat: Fraction


def _first_head(s: _Slots) -> int:
    """The line's first note: nearest its window's middle, never doubling a lone bass -- an octave over the arrival
    is no chord (Bob, D/1004 bar 5)."""
    strike = s.plan.strikes[0]
    lone: int | None = strike.bass % _PITCH_CLASSES if not strike.members else None  # lawcheck: L028 pc
    firsts: list[int] = candidates(pm=s.pm, slot=s.slots[0], floor=s.windows[0][0], ceiling=s.windows[0][1],
                                    near=None, moves=0, heading=1)
    return next((q for q in firsts if sounding(pos=q, pm=s.pm, slot=s.slots[0]) % _PITCH_CLASSES != lone),  # lawcheck: L028
                firsts[0])


def _fitting(s: _Slots, *, k: int, head: int, cand: int) -> tuple[list[list[int]], list[list[int]]]:
    """Slot *k*'s paths from *head* into *cand*, and those that fit: inside the window, no false relation into the
    next strike, and no parallel perfect with the bass on any pair the checker reads into it -- the note just before,
    the notes one subdivision and one beat before (metric_parallels) and the slot's own first note (beat_octaves)."""
    n: int = len(s.groups[k])
    ways = [p[:-1] for p in scale_ways(pm=s.pm, slot=s.slots[k], start=head, target=cand, n=n + 1)]
    arrival: int = sounding(pos=cand, pm=s.pm, slot=s.slots[k + 1])
    basses: tuple[int, int] = (s.plan.strikes[k].bass, s.plan.strikes[k + 1].bass)
    into: Fraction = s.plan.strikes[k + 1].onset
    reads: set[Fraction] = {into - s.sub, into - s.beat, s.groups[k][0][0]}
    fit = [p for p in ways
           if path_ok(path=p, pm=s.pm, slot=s.slots[k], floor=s.windows[k][0], ceiling=s.windows[k][1])
           and no_false_relation(path=p, pm=s.pm, slot=s.slots[k], following=s.slots[k + 1], head=cand)
           and not any(parallel_perfect(sounding(pos=q, pm=s.pm, slot=s.slots[k]), arrival, *basses)
                       for j, ((onset, _value), q) in enumerate(zip(s.groups[k], p))
                       if onset in reads or j == len(p) - 1)]
    return ways, fit


def _next_slot(s: _Slots, *, k: int, head: int, heading: int, shape: tuple[int, ...]) -> tuple[int, list[int]]:
    """Slot *k*'s path and the next slot's first note: the first candidate (`_candidates`) with a fitting path, the
    path drawing a contour other than the slot before it (Bob, D/1004: "four identical arches")."""
    refused: list[str] = []
    for cand in candidates(pm=s.pm, slot=s.slots[k + 1], floor=s.windows[k + 1][0], ceiling=s.windows[k + 1][1],
                            near=head, moves=len(s.groups[k]), heading=heading):
        ways, fit = _fitting(s, k=k, head=head, cand=cand)
        if fit:
            fresh = [p for p in fit if tuple(b - a for a, b in zip(p, p[1:])) != shape]
            return cand, (fresh or fit)[0]
        shapes = [[sounding(pos=q, pm=s.pm, slot=s.slots[k]) for q in p] for p in ways]
        refused.append(f"{sounding(pos=cand, pm=s.pm, slot=s.slots[k + 1])}: every path {shapes} leaves the window, "
                       f"ends on a false relation or moves in parallel perfects with the bass")
    assert False, (
        f"support {s.plan.draw.witness}: no tone of {s.slots[k + 1].numeral} at {s.plan.strikes[k + 1].onset} lets the "
        f"runner walk into it inside {s.windows[k]} without a parallel perfect against the bass: {'; '.join(refused)}")


def plan_runner(*, plan: SupportPlan, grid: HarmonicGrid, key: str, start: Fraction, metre: tuple[int, int],
                hand: tuple[int, int], ceiling: int) -> list[tuple[Fraction, Fraction, int, int]]:
    """The runner's notes (onset, value, MIDI, position): slot by slot, each walking into the next's first note."""
    s = _Slots(plan=plan, pm=key_pos_midi(key=key),
               groups=_by_strike(plan=plan, onsets=runner_onsets(plan=plan, start=start, bar=bar_length(metre=metre))),
               slots=[slot_at(grid=grid, onset=strike.onset) for strike in plan.strikes],
               windows=[plan.window(k=k, hand=hand, ceiling=ceiling) for k in range(len(plan.strikes))],
               sub=subdivision_length(metre=metre), beat=beat_length(metre=metre))
    last: int = len(plan.strikes) - 1
    heads: list[int] = [_first_head(s)]
    shape: tuple[int, ...] = ()                 # the last slot's contour, as moves: the next slot draws another
    paths: list[list[int]] = []
    for k in range(last):
        heading: int = 1 if 2 * (k + 1) <= last else -1         # the arch: rising, then falling into the close
        head, path = _next_slot(s, k=k, head=heads[k], heading=heading, shape=shape)
        heads.append(head)
        paths.append(path)
        shape = tuple(b - a for a, b in zip(path, path[1:]))
    paths.append(last_run(head=heads[last], n=len(s.groups[last]), goal=sum(s.windows[last]) // 2, pm=s.pm,
                           slot=s.slots[last], window=s.windows[last], witness=plan.draw.witness))
    out: list[tuple[Fraction, Fraction, int, int]] = []
    for k, (group, path) in enumerate(zip(s.groups, paths)):
        out.extend((onset, value, sounding(pos=q, pm=s.pm, slot=s.slots[k]), q) for (onset, value), q in zip(group, path))
    return out
