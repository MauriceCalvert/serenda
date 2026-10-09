"""The RUNNER over a support with INNER PARTS (docs/Tier3_Design/toccata.md S6e.2, S6e.4 items 5-8, S6f): the line
half of `realizer.realize_support` where the support's members are voices.

- **Heads.** Where a beat holds two or more runner notes, every beat's first note is a head; else every strike's. A
  head is a TRIAD tone of its slot inside its strike's window (`SupportPlan.window`: above the support's sounding top,
  the alto, up to the hand's range). Heads are tried nearest a planned contour first (`sweep_contour.anchor`, linear
  between waypoints): the first window's floor raised by the row's `runner_start_height` (or, after another span, the
  top's last pitch there, `SupportPlan.lead_from`), the planning ceiling at the
  row's `runner_apex_at`, the last window's middle (the close's seat) at the end. A head never repeats the head before
  it nor the one before that (a looped beat is a literal repeat, an ERROR; a returning head rocks).
- **Between heads** the notes walk by step through the slot's scale (`support_paths.scale_ways`, spare notes turned),
  inside the window.
- **Costs, one unit each (S6f):** every checker warning the runner adds against a support part
  (`realizer.support_cost`); every note above the planning ceiling (the hand's `tessitura_high`); a strike's head over
  a slot whose third is raised that is not that third (the dominant sounds hollow); a false relation into the next
  strike. The search (`realizer.support_beats_search`) ranks by them and never refuses on one.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.constants_sweep import CHORD_THIRD_INTERVALS as _THIRD
from common.constants_sweep import CHORD_TONE_INTERVALS as _TRIAD
from common.domain import HarmonicSlot
from common.domain_support import SupportPlan
from playability.playability_hand_reach import ReachBody
from realizer.line_steps import chord_positions, sounding
from realizer.sweep_contour import anchor
from register.skeleton import PosMidi

_PITCH_CLASSES: int = 12
_BEAT_HEADS_FROM: int = 2       # a beat of this many runner notes or more has its own head
SHAPES: int = 3                 # step shapes priced between two heads
BRANCH: int = 4                 # head candidates priced at each head
BUDGET: int = 6000              # segments priced in all

Line = list[tuple[Fraction, Fraction, int]]


@dataclass(frozen=True)
class BeatRequest:
    plan: SupportPlan
    slots: tuple[HarmonicSlot, ...]                 # one per strike
    following: HarmonicSlot | None                  # the slot after the span (the close's)
    notes: tuple[tuple[Fraction, Fraction], ...]    # the runner's (onset, value), in time order
    windows: tuple[tuple[int, int], ...]            # one per strike, up to the hand's range
    soft_ceiling: int                               # the planning ceiling: a note above it costs one
    support: dict[int, Line]                        # every support part's notes
    part: int
    key: str
    body: ReachBody
    metre: tuple[int, int]
    beat: Fraction

    def strike(self, i: int) -> int:
        return max(k for k, s in enumerate(self.plan.strikes) if s.onset <= self.notes[i][0])


def heads(r: BeatRequest) -> list[int]:
    """The runner notes that are heads (module docstring), the first always among them."""
    return head_indices(plan=r.plan, notes=r.notes, beat=r.beat)


def head_indices(*, plan: SupportPlan, notes: tuple[tuple[Fraction, Fraction], ...], beat: Fraction) -> list[int]:
    """`heads` read from the plan alone, before the runner exists: the inner parts' search reserves room for them
    (`planner.support_reserve.reserve`, toccata_implement.md S4n.1)."""
    if beat / notes[0][1] >= _BEAT_HEADS_FROM:
        span: Fraction = plan.strikes[0].onset
        beats: set[Fraction] = {span + j * beat for j in range(len(notes))}
        return [i for i, (o, _v) in enumerate(notes) if o in beats]
    starts: set[Fraction] = {s.onset for s in plan.strikes}
    return [i for i, (o, _v) in enumerate(notes) if o in starts]


def heads_per_strike(*, plan: SupportPlan, notes: tuple[tuple[Fraction, Fraction], ...], beat: Fraction
                     ) -> tuple[int, ...]:
    """How many runner heads fall in each of the plan's strikes."""
    onsets: list[Fraction] = [notes[i][0] for i in head_indices(plan=plan, notes=notes, beat=beat)]
    return tuple(sum(1 for o in onsets if s.onset <= o < s.onset + s.duration) for s in plan.strikes)


def target(r: BeatRequest, i: int) -> float:
    """The arch's pitch at runner note *i* (module docstring)."""
    last: int = len(r.notes) - 1
    draw = r.plan.draw
    lo, _hi = r.windows[0]
    start: float = (lo + draw.runner_start_height * (r.soft_ceiling - lo) if r.plan.lead_from is None
                    else float(r.plan.lead_from))
    points = ((0.0, start), (draw.runner_apex_at, float(r.soft_ceiling)),
              (1.0, sum(r.windows[-1]) / 2))
    return anchor(points, i / last)


def hollow(r: BeatRequest, *, i: int, pm: PosMidi, q: int) -> int:
    """1 where note *i* is a strike's head over a slot that raises its third and *q* is not that third, else 0."""
    k: int = r.strike(i)
    slot: HarmonicSlot = r.slots[k]
    raised = frozenset((pc + 1) % _PITCH_CLASSES for pc in slot.raised_natural_pcs)  # lawcheck: L028
    third = frozenset(pc for pc in slot.chord_pcs if (pc - slot.root_pc) % _PITCH_CLASSES in _THIRD) & raised  # lawcheck: L028
    on_strike: bool = r.notes[i][0] == r.plan.strikes[k].onset
    return int(on_strike and bool(third) and sounding(pos=q, pm=pm, slot=slot) % _PITCH_CLASSES not in third)  # lawcheck: L028


def candidates(r: BeatRequest, *, i: int, pm: PosMidi) -> list[int]:
    """Head note *i*'s positions: triad tones in its window, nearest the arch first."""
    k: int = r.strike(i)
    slot: HarmonicSlot = r.slots[k]
    goal: float = target(r, i)
    cands = [q for q in chord_positions(pm=pm, slot=slot, lo=r.windows[k][0], hi=r.windows[k][1])
             if (sounding(pos=q, pm=pm, slot=slot) - slot.root_pc) % _PITCH_CLASSES in _TRIAD]  # lawcheck: L028
    return sorted(cands, key=lambda q: (abs(sounding(pos=q, pm=pm, slot=slot) - goal), q))
