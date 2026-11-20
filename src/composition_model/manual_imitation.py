"""Staggered manual entries and an overlapping handoff before the feet enter."""

from fractions import Fraction
from itertools import pairwise

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import GestureCell, HarmonicSlot, Scoring
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_pedal_opening import turn_run
from composition_model.manual_pedal_theme import head_line
from rng import RngSource
from theory.grid_harmony import degree_of_pc, natural_scale_pcs

_UNIT = Fraction(1, 16)
_ENTRY_OFFSETS = (Fraction(1, 4), Fraction(1, 2))
_THIRDS = (3, 4)
_RUN_REACH = 7


def draw_imitation_delay(*, cell: GestureCell, rng: RngSource) -> Fraction:
    """The opening call has enough room to state the entire head."""
    return max(sum(cell.durations, Fraction(0)), rng.choice(_ENTRY_OFFSETS))


def _extend(*, cell: GestureCell, span: Fraction, direction: int) -> GestureCell:
    """Continue a subject statement with a directed run up to its handoff."""
    room = (span - sum(cell.durations, Fraction(0))) / _UNIT
    assert room >= 0 and room.denominator == 1, f"imitation window leaves {room} semiquavers after the head"
    if room == 0:
        return cell
    steps = int(room)
    target = direction * min(steps, _RUN_REACH)
    travel = (0,) + turn_run(current=0, target=target, attacks=steps)
    return GestureCell(intervals=cell.intervals + tuple(b - a for a, b in pairwise(travel)),
                       durations=cell.durations + (_UNIT,) * steps)


def _overlap(*, answer: Line, slot: HarmonicSlot, above: bool) -> tuple[Fraction, Fraction, int]:
    """A diatonic third on the answer's first attack makes the exchange overlap."""
    onset, duration, pitch = answer[0]
    direction = 1 if above else -1
    scale = natural_scale_pcs(slot.local_key)
    candidates = (pitch + direction * third for third in _THIRDS)
    hold = next(p for p in candidates if p % PIECE_OCTAVE_SEMITONES in scale)
    return onset, min(duration, _UNIT), hold


def running_imitation_bar(
    *, slot: HarmonicSlot, cell: GestureCell, degree: int, index: int, delay: Fraction,
    parts: SectionParts, scoring: Scoring,
) -> dict[int, Line]:
    """One manual states the head and the other enters at the octave."""
    upper, lower = parts.lead, parts.inner[-1]
    upper_first = index % 2 == 0  # lawcheck: L028 index within two alternating manual roles
    lead, follow = (upper, lower) if upper_first else (lower, upper)
    high_octaves, low_octaves = (4, 5, 3), (3, 2, 4)
    anchor = degree + degree_of_pc(pc=slot.root_pc, key=slot.local_key) - 1
    statement = head_line(
        cell=_extend(cell=cell, span=delay, direction=-1 if upper_first else 1),
        key=slot.local_key, degree=anchor, onset=slot.start,
        octaves=high_octaves if upper_first else low_octaves,
        instrument=scoring.assignments[lead], fragment=False)
    answer = head_line(
        cell=_extend(cell=cell, span=slot.end - slot.start - delay, direction=1 if upper_first else -1),
        key=slot.local_key, degree=anchor, onset=slot.start + delay,
        octaves=low_octaves if upper_first else high_octaves,
        instrument=scoring.assignments[follow], fragment=False)
    return {lead: statement + (_overlap(answer=answer, slot=slot, above=upper_first),), follow: answer}
