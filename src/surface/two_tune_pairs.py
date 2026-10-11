"""The PAIRS of a two-tune bar, rule by rule (docs/Tier3_Design/scarlatti_two_tunes.md S5.2; the plan
`common.domain_two_tune`): each pair is (upper tune, lower tune) in scale steps of the bar's local key, computed from
the tunes' state where the bar before left them. A tune that would leave the compass turns both tunes round -- the
direction may turn (S2.1 (3)) -- so the executor never backtracks. Pure; `surface.two_tune_fill` interleaves.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from common.domain_two_tune import (TWO_TUNE_ARPEGGIO, TWO_TUNE_CHORD_STEPPING, TWO_TUNE_PAIR_SEQUENCE,
                                    TwoTuneBar)
from surface.melody_chord_tones import _chord_tones_near

PosMidi = Callable[[int], int]
_MIN_SPACING: int = 2                                # the tunes stay a 3rd or more apart


@dataclass(frozen=True)
class Tunes:
    """Where the two tunes are: the upper and lower tune's last positions, the pair sequence's beat note, the
    direction the tunes are travelling (+1 / -1)."""
    upper: int
    lower: int
    beat: int
    direction: int


def chord_tone(*, base: int, near: int, direction: int, count: int) -> int:
    """The *count*-th chord tone beyond *near* in *direction* (the triad over *base*)."""
    beyond: list[int] = sorted((p for p in _chord_tones_near(base_pos=base, near=near) if (p - near) * direction > 0),
                               key=lambda p: abs(p - near))
    assert len(beyond) >= count, f"no {count} chord tones beyond {near} -- a triad spans an octave in seven steps"
    return beyond[count - 1]


def _inside(pair: tuple[int, int], pos_midi: PosMidi, low: int, high: int) -> bool:
    return low <= pos_midi(pair[1]) and pos_midi(pair[0]) <= high


def next_pair(*, plan: TwoTuneBar, at: Tunes, base: int, pos_midi: PosMidi, low: int, high: int) -> Tunes:
    """The tunes one pair on from *at*: the rule's move, turned round at the compass edge or where the tunes would
    close to under a 3rd."""
    ways: list[Tunes] = [_move(plan=plan, at=at, base=base, direction=d) for d in (at.direction, -at.direction)]
    fit: list[Tunes] = [t for t in ways if _inside((t.upper, t.lower), pos_midi, low, high)
                        and t.upper - t.lower >= _MIN_SPACING]
    assert fit, (f"{plan.rule}: the tunes at {at} can move neither way inside [{low}, {high}] -- the planner seated "
                 f"the topic in a compass too narrow for it")
    return fit[0]


def _move(*, plan: TwoTuneBar, at: Tunes, base: int, direction: int) -> Tunes:
    if plan.rule == TWO_TUNE_PAIR_SEQUENCE:
        beat: int = at.beat + plan.move * (1 if direction == at.direction else -1)
        partner: int = beat + plan.cell
        return Tunes(upper=max(beat, partner), lower=min(beat, partner), beat=beat, direction=direction)
    if plan.rule == TWO_TUNE_ARPEGGIO:
        lower: int = chord_tone(base=base, near=at.lower, direction=direction, count=abs(plan.move))
        return Tunes(upper=chord_tone(base=base, near=lower, direction=1, count=plan.cell), lower=lower, beat=lower,
                     direction=direction)
    fixed: int = at.upper if plan.fixed_upper else at.lower
    moving: int = (at.lower if plan.fixed_upper else at.upper) + direction
    if plan.rule == TWO_TUNE_CHORD_STEPPING:
        fixed = chord_tone(base=base, near=fixed, direction=direction, count=1)
    upper, lower = (fixed, moving) if plan.fixed_upper else (moving, fixed)
    return Tunes(upper=upper, lower=lower, beat=fixed, direction=direction)
