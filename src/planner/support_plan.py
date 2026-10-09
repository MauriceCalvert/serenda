"""Plan a STRUCK SUPPORT under a running line (docs/Tier3_Design/toccata.md S6d.2 item 5): the struck bass of the
Adagio opening's span and of the approach.

One STRIKE per harmony slot of the span, held to the next: its bass is the slot's root -- the first in the lowest
octave at or above the support part's planning floor (the left hand's `tessitura_low`), each later one in the octave
nearest the bass before it, inside [floor, the part's planning ceiling less the hand's reach] so the parts above it
still fit the hand. The first strike after a bass landing sounds the tonic (S6b rule 4); a span after another
(T2's approach, S6h.3) lands nowhere: its first strike sounds its slot's root, nearest the bass before it (*near*).
The parts above the bass are VOICES, the inner parts (`planner.support_inner`, S6e); the two-part support's chord
members above a lone bass were deleted 2026-10-09 with their render (`realizer.realize_support`).

The runner runs in ONE note value over the span: the power of two whose count per bar is nearest, in log, the
witness's MEAN runner onsets per bar (S6d.6: a value per bar read as "a sampler", Bob Cm/1000).
"""
from __future__ import annotations

import math
from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from common.domain_support import Strike, SupportDraw, SupportPlan

_PITCH_CLASSES: int = 12
# The note values a running line may take, half note down to the 32nd: the powers of two the witnesses run in.
_RUNNER_VALUES: tuple[Fraction, ...] = tuple(Fraction(1, 2 ** k) for k in range(1, 6))


def runner_value(*, onsets: float, bar: Fraction) -> Fraction:
    """The power-of-two value whose count per bar is nearest *onsets* in log (the slower on a tie)."""
    assert onsets >= 1, f"a running line sounds at least once a bar, got {onsets} onsets"
    return min(_RUNNER_VALUES, key=lambda v: (abs(math.log2(bar / v) - math.log2(onsets)), -v))


def bass_pitch(*, pc: int, floor: int, ceiling: int, near: int | None) -> int:
    """The MIDI of pitch class *pc* inside [*floor*, *ceiling*]: the lowest where *near* is None, else the one
    nearest *near* (the lower on a tie)."""
    options: list[int] = list(range(floor + (pc - floor) % _PITCH_CLASSES, ceiling + 1, _PITCH_CLASSES))  # lawcheck: L028
    assert options, f"no pitch of class {pc} lies in the bass window {floor}-{ceiling}"
    return options[0] if near is None else min(options, key=lambda m: (abs(m - near), m))


def _span_slots(*, grid: HarmonicGrid, start: Fraction, end: Fraction) -> list[HarmonicSlot]:
    return [s for s in grid.slots if s.start < end and s.end > start]


def plan_support(
    *, draw: SupportDraw, grid: HarmonicGrid, start_bar: int, bar: Fraction, bass_floor: int, bass_ceiling: int,
    tonic_pc: int, landing: bool = True, near: int | None = None,
) -> SupportPlan:
    """The span's strikes and the runner's values (module docstring)."""
    start: Fraction = (start_bar - 1) * bar
    end: Fraction = start + draw.bars * bar
    strikes: list[Strike] = []
    for k, slot in enumerate(_span_slots(grid=grid, start=start, end=end)):
        onset, until = max(slot.start, start), min(slot.end, end)
        pc: int = tonic_pc if k == 0 and landing else slot.root_pc
        bass: int = bass_pitch(pc=pc, floor=bass_floor, ceiling=bass_ceiling,
                               near=strikes[-1].bass if strikes else near)
        strikes.append(Strike(onset=onset, duration=until - onset, bass=bass))
    value: Fraction = runner_value(onsets=sum(draw.runner_onsets_per_bar) / draw.bars, bar=bar)
    return SupportPlan(draw=draw, strikes=tuple(strikes), values=(value,) * draw.bars)
