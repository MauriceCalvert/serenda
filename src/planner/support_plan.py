"""Plan a STRUCK SUPPORT under a running line (docs/Tier3_Design/toccata.md S6d.2 item 5): the chord technique's
producer (S4) on the Adagio opening's span.

One STRIKE per harmony slot of the span, held to the next: its bass is the slot's root -- the first in the lowest
octave at or above the support part's planning floor (the left hand's `tessitura_low`), each later one in the octave
nearest the bass before it, inside [floor, the part's planning ceiling less the hand's reach] so a chord above it
still fits the hand. The first strike after a bass landing sounds the tonic (S6b rule 4); a span after another
(T2's approach, S6h.3) lands nowhere: its first strike sounds its slot's root, nearest the bass before it (*near*).
In bar `i` the first
`struck_per_bar[i]` strikes are CHORDS, sized by the drawn witness's `struck_sizes` less the runner's note and capped
at the hand's `max_simultaneous`. Their members are TRIAD tones -- the third, the fifth, or the root where the bass
is not on it -- never the chord's seventh and never a raised natural (the leading tone is the runner's to state and
resolve), no pitch class doubled, the stack inside the hand's reach; the first chord takes the third first, every
later one the members nearest the chord before it, so the support moves as voices, not as stacked chords (S6d.6:
chosen chord by chord they left a seventh unresolved, a doubled leading note and a false relation, Bob Dm/1002).
The members are CANDIDATES: the render certifies each against the line it runs over them (`realizer.realize_support`).

The runner runs in ONE note value over the span: the power of two whose count per bar is nearest, in log, the
witness's MEAN runner onsets per bar (S6d.6: a value per bar read as "a sampler", Bob Cm/1000).
"""
from __future__ import annotations

import math
from fractions import Fraction
from itertools import combinations

from common.domain import HarmonicGrid, HarmonicSlot
from common.domain_support import Strike, SupportDraw, SupportPlan

_PITCH_CLASSES: int = 12
# The note values a running line may take, half note down to the 32nd: the powers of two the witnesses run in.
_RUNNER_VALUES: tuple[Fraction, ...] = tuple(Fraction(1, 2 ** k) for k in range(1, 6))
_THIRD, _FIFTH, _ROOT = frozenset({3, 4}), frozenset({6, 7, 8}), frozenset({0})
# Which member a chord takes first: the third, then the fifth, the root (when the bass is not it). A seventh is never
# a member: the support holds it unprepared and unresolved under the runner.
_MEMBER_PRIORITY: tuple[frozenset[int], ...] = (_THIRD, _FIFTH, _ROOT)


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


def _raised(slot: HarmonicSlot) -> frozenset[int]:
    """The pitch classes *slot* sounds raised (its raised naturals, a semitone up)."""
    return frozenset((pc + 1) % _PITCH_CLASSES for pc in slot.raised_natural_pcs)  # lawcheck: L028 pc


def member_options(*, slot: HarmonicSlot, bass: int, reach: int) -> list[int]:
    """The pitches a member of *slot* may take above *bass*, in priority order: its third, fifth and (off the bass)
    root, nearest above the bass inside *reach*; never its seventh, a raised natural or the bass's own class."""
    out: list[int] = []
    for interval in _MEMBER_PRIORITY:
        for pc in sorted(slot.chord_pcs - _raised(slot)):
            above: int = (pc - bass) % _PITCH_CLASSES  # lawcheck: L028 pc fold
            if (pc - slot.root_pc) % _PITCH_CLASSES in interval and 0 < above <= reach:  # lawcheck: L028
                out.append(bass + above)
    return out


def chord_members(*, slot: HarmonicSlot, bass: int, count: int, reach: int,
                  before: tuple[int, ...] = ()) -> tuple[int, ...]:
    """*count* members of *slot* (`member_options`): the first in priority order where no chord precedes, else the
    set nearest the previous chord's members (*before*), paired low to low -- the support moving as voices."""
    options: list[int] = member_options(slot=slot, bass=bass, reach=reach)
    count = min(count, len(options))
    if not count:
        return ()
    if not before:
        return tuple(sorted(options[:count]))
    return tuple(min((tuple(sorted(c)) for c in combinations(options, count)),
                     key=lambda c: (sum(abs(m - b) for m, b in zip(c, before)), c)))


def _span_slots(*, grid: HarmonicGrid, start: Fraction, end: Fraction) -> list[HarmonicSlot]:
    return [s for s in grid.slots if s.start < end and s.end > start]


def plan_support(
    *, draw: SupportDraw, grid: HarmonicGrid, start_bar: int, bar: Fraction, bass_floor: int, bass_ceiling: int,
    reach: int, max_simultaneous: int, tonic_pc: int, with_members: bool, landing: bool = True, near: int | None = None,
) -> SupportPlan:
    """The span's strikes and the runner's values (module docstring). *with_members* is False where the support has
    inner parts (toccata.md S6e): the members are voices there (`planner.support_inner`), never notes in the bass's."""
    start: Fraction = (start_bar - 1) * bar
    end: Fraction = start + draw.bars * bar
    slots: list[HarmonicSlot] = _span_slots(grid=grid, start=start, end=end)
    sizes: list[int] = list(draw.struck_sizes)
    strikes: list[Strike] = []
    chords_left: dict[int, int] = dict(enumerate(draw.struck_per_bar))
    sizes_by_bar: dict[int, list[int]] = {}
    for i, n in enumerate(draw.struck_per_bar):
        sizes_by_bar[i], sizes = sizes[:n], sizes[n:]
    for k, slot in enumerate(slots):
        onset, until = max(slot.start, start), min(slot.end, end)
        b: int = int((onset - start) // bar)
        pc: int = tonic_pc if k == 0 and landing else slot.root_pc
        bass: int = bass_pitch(pc=pc, floor=bass_floor, ceiling=bass_ceiling,
                               near=strikes[-1].bass if strikes else near)
        members: tuple[int, ...] = ()
        if chords_left[b] and with_members:
            size: int = sizes_by_bar[b][draw.struck_per_bar[b] - chords_left[b]]
            chords_left[b] -= 1
            before: tuple[int, ...] = next((s.members for s in reversed(strikes) if s.members), ())
            members = chord_members(slot=slot, bass=bass, count=max(0, min(size - 1, max_simultaneous) - 1),
                                    reach=reach, before=before)
        strikes.append(Strike(onset=onset, duration=until - onset, bass=bass, members=members))
    value: Fraction = runner_value(onsets=sum(draw.runner_onsets_per_bar) / draw.bars, bar=bar)
    return SupportPlan(draw=draw, strikes=tuple(strikes), values=(value,) * draw.bars)
