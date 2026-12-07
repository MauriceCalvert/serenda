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


def partner(*, base: int, beat: int, cell: int, move: int) -> int:
    """A pair sequence's partner: the chord tone within a step of its planned place (`beat + cell`), on the cell's side,
    a 3rd or more from the beat note and beyond where the beat note moves next (else the line repeats or stops
    zigzagging: T3's tests), nearest that place -- so the tunes' distance moves with the harmony; the planned place
    itself (a passing note, which the plan's own validity already keeps beyond the move) where no chord tone fits."""
    target: int = beat + cell
    side: int = 1 if cell > 0 else -1
    reach: int = max(_MIN_SPACING, move * side + 1)
    tones: list[int] = [p for p in _chord_tones_near(base_pos=base, near=target)
                        if abs(p - target) <= 1 and (p - beat) * side >= reach]
    return min(tones, key=lambda p: (abs(p - target), p)) if tones else target


def _inside(pair: tuple[int, int], pos_midi: PosMidi, low: int, high: int) -> bool:
    return low <= pos_midi(pair[1]) and pos_midi(pair[0]) <= high


def next_pair(*, plan: TwoTuneBar, at: Tunes, base: int, pos_midi: PosMidi, low: int, high: int,
              accent: bool = False) -> Tunes:
    """The tunes one pair on from *at*: the rule's move, turned round at the compass edge or where the tunes would
    close to under a 3rd. On an *accent* (the bar's downbeat) the pair's first note is a chord tone -- the nearest one,
    in the direction of travel first, then against it (Dm/4's T3 compose: a pair sequence put B-flat on a downbeat its
    chord lacked, and no legal bass existed under it; `melody_fill` snaps its accents the same way) -- a HELD tune too,
    where it sounds first and the bar's chord lacks it: the pedal moves to the chord (his held note is a chord tone at
    87% of its notes; the gait bass has no consonant chord tone under a non-chord downbeat)."""
    fit: list[Tunes] = _fitting(plan=plan, at=at, base=base, pos_midi=pos_midi, low=low, high=high, accent=accent)
    assert fit, (f"{plan.rule}: the tunes at {at} can move neither way inside [{low}, {high}] and keep the zigzag -- "
                 f"the planner seated the topic in a compass too narrow for it")
    return fit[0]


def _fitting(*, plan: TwoTuneBar, at: Tunes, base: int, pos_midi: PosMidi, low: int, high: int,
             accent: bool) -> list[Tunes]:
    """The pairs `next_pair` may take from *at*, in its order of preference."""
    ways: list[Tunes] = [_move(plan=plan, at=at, base=base, direction=d, snap=s if accent else 0)
                         for d in (at.direction, -at.direction) for s in (d, -d)]
    return [t for t in ways if _inside((t.upper, t.lower), pos_midi, low, high)
            and t.upper - t.lower >= _MIN_SPACING and _zigzags(plan=plan, at=at, moved=t)]


def continues(*, plan: TwoTuneBar, at: Tunes, base: int, pos_midi: PosMidi, low: int, high: int) -> bool:
    """Whether a seated pair *at* sits inside [*low*, *high*] and leaves `next_pair` a pair to take: the executor's own
    test, one pair on, which a seat reads so the band binds before the topic is made."""
    return (_inside((at.upper, at.lower), pos_midi, low, high)
            and bool(_fitting(plan=plan, at=at, base=base, pos_midi=pos_midi, low=low, high=high, accent=False)))


def _zigzags(*, plan: TwoTuneBar, at: Tunes, moved: Tunes) -> bool:
    """Whether the next pair's first note turns the line back from the last note sounded: above it when the pair opens
    on the upper tune (that note was the lower tune's), below it otherwise -- never the same note (Dm/4's T3 compose:
    a turn at the compass edge sent a pair sequence's beat note onto the chord tone its partner had just taken)."""
    return moved.upper > at.lower if plan.upper_first else moved.lower < at.upper


def on_chord(*, base: int, p: int, snap: int) -> int:
    """*p*, or where it is no chord tone the next one beyond it in direction *snap* (0: *p* as it is)."""
    return p if not snap or p in _chord_tones_near(base_pos=base, near=p) else chord_tone(
        base=base, near=p, direction=snap, count=1)


def _move(*, plan: TwoTuneBar, at: Tunes, base: int, direction: int, snap: int = 0) -> Tunes:
    if plan.rule == TWO_TUNE_PAIR_SEQUENCE:
        beat: int = on_chord(base=base, p=at.beat + abs(plan.move) * direction, snap=snap)  # turns included
        other: int = partner(base=base, beat=beat, cell=plan.cell, move=plan.move)
        return Tunes(upper=max(beat, other), lower=min(beat, other), beat=beat, direction=direction)
    if plan.rule == TWO_TUNE_ARPEGGIO:
        lower: int = chord_tone(base=base, near=at.lower, direction=direction, count=abs(plan.move))
        return Tunes(upper=chord_tone(base=base, near=lower, direction=1, count=plan.cell), lower=lower, beat=lower,
                     direction=direction)
    fixed: int = at.upper if plan.fixed_upper else at.lower
    moving: int = (at.lower if plan.fixed_upper else at.upper) + direction
    if plan.upper_first != plan.fixed_upper:         # the moving tune sounds first: it takes the accent
        moving = on_chord(base=base, p=moving, snap=snap)
    else:                                            # the held tune sounds first: it takes the accent
        fixed = on_chord(base=base, p=fixed, snap=snap)
    if plan.rule == TWO_TUNE_CHORD_STEPPING:
        fixed = chord_tone(base=base, near=fixed, direction=direction, count=1)
    upper, lower = (fixed, moving) if plan.fixed_upper else (moving, fixed)
    return Tunes(upper=upper, lower=lower, beat=fixed, direction=direction)
