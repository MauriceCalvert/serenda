"""Staggered manual entries and an overlapping handoff before the feet enter."""

from dataclasses import replace
from fractions import Fraction
from itertools import pairwise

from common.constants import DIATONIC_DEGREE_COUNT
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import GestureCell, HarmonicSlot, Instrument, Scoring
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
_HIGH_OCTAVES, _LOW_OCTAVES = (4, 5, 3), (3, 2, 4)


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


def _pitch_at_third(pitch: int, scale: tuple[int, ...], direction: int) -> int:
    candidates = (pitch + direction * third for third in _THIRDS)
    return next(p for p in candidates if p % PIECE_OCTAVE_SEMITONES in scale)


def parallel_flourish(
    *, slot: HarmonicSlot, cell: GestureCell, parts: SectionParts, scoring: Scoring,
) -> dict[int, Line]:
    """Keep both hands in one register plan so every attack stays a third apart."""
    upper, lower = parts.lead, parts.inner[-1]
    high, low = scoring.assignments[upper], scoring.assignments[lower]
    compass = replace(low, sounding_low=max(low.sounding_low, high.sounding_low - min(_THIRDS)),
                      sounding_high=min(low.sounding_high, high.sounding_high - max(_THIRDS)))
    bass = manual_sequence_link(slot=slot, cell=cell, instrument=compass)
    scale = natural_scale_pcs(slot.local_key)
    return {upper: tuple((onset, duration, _pitch_at_third(pitch, scale, 1))
                         for onset, duration, pitch in bass), lower: bass}


def _overlap(*, answer: Line, slot: HarmonicSlot, above: bool) -> tuple[Fraction, Fraction, int]:
    """A diatonic third on the answer's first attack makes the exchange overlap."""
    onset, duration, pitch = answer[0]
    direction = 1 if above else -1
    scale = natural_scale_pcs(slot.local_key)
    hold = _pitch_at_third(pitch, scale, direction)
    return onset, min(duration, _UNIT), hold


def manual_sequence_link(*, slot: HarmonicSlot, cell: GestureCell, instrument: Instrument) -> Line:
    """Transpose one subject-derived running model onto the planned root."""
    anchor = degree_of_pc(pc=slot.root_pc, key=slot.local_key)
    if anchor == DIATONIC_DEGREE_COUNT:
        anchor -= DIATONIC_DEGREE_COUNT
    span = slot.end - slot.start - _ENTRY_OFFSETS[0]
    model = _extend(cell=cell, span=span, direction=1 if sum(cell.intervals) >= 0 else -1)
    return head_line(cell=model, key=slot.local_key, degree=anchor, onset=slot.start,
                     octaves=_HIGH_OCTAVES, instrument=instrument, fragment=False)


def register_call(
    *, slot: HarmonicSlot, cell: GestureCell, degree: int, upper: bool, parts: SectionParts, scoring: Scoring,
) -> dict[int, Line]:
    """Place the same call at opposite ends of the manual compass."""
    part = parts.lead if upper else parts.inner[-1]
    return {part: head_line(cell=cell, key=slot.local_key, degree=degree, onset=slot.start,
                            octaves=(5, 4) if upper else _LOW_OCTAVES,
                            instrument=scoring.assignments[part], fragment=False)}


def manual_echo_bar(
    *, slot: HarmonicSlot, cell: GestureCell, parts: SectionParts, scoring: Scoring,
) -> dict[int, Line]:
    """Pass the same subject head from one manual to the other without overlap."""
    upper, lower = parts.lead, parts.inner[-1]
    reply = slot.start + (slot.end - slot.start) / 2
    assert sum(cell.durations) <= reply - slot.start, "the subject head must fit each half of the echo"
    anchor = degree_of_pc(pc=slot.root_pc, key=slot.local_key)
    return {
        upper: head_line(cell=cell, key=slot.local_key, degree=anchor, onset=slot.start,
                         octaves=_HIGH_OCTAVES, instrument=scoring.assignments[upper], fragment=False),
        lower: head_line(cell=cell, key=slot.local_key, degree=anchor, onset=reply,
                         octaves=_LOW_OCTAVES, instrument=scoring.assignments[lower], fragment=False),
    }


def abrupt_entry_bar(
    *, slot: HarmonicSlot, cell: GestureCell, degree: int, parts: SectionParts, scoring: Scoring,
) -> dict[int, Line]:
    """Overlap the manuals at the first interval of the subject."""
    fragment = GestureCell(intervals=cell.intervals[:1], durations=cell.durations[:2])
    return running_imitation_bar(slot=slot, cell=fragment, degree=degree, index=0,
                                 delay=sum(fragment.durations, Fraction(0)), parts=parts, scoring=scoring)


def running_imitation_bar(
    *, slot: HarmonicSlot, cell: GestureCell, degree: int, index: int, delay: Fraction,
    parts: SectionParts, scoring: Scoring,
) -> dict[int, Line]:
    """One manual states the head and the other enters at the octave."""
    upper, lower = parts.lead, parts.inner[-1]
    upper_first = index % 2 == 0  # lawcheck: L028 index within two alternating manual roles
    lead, follow = (upper, lower) if upper_first else (lower, upper)
    anchor = degree + degree_of_pc(pc=slot.root_pc, key=slot.local_key) - 1
    statement = head_line(
        cell=_extend(cell=cell, span=delay, direction=-1 if upper_first else 1),
        key=slot.local_key, degree=anchor, onset=slot.start,
        octaves=_HIGH_OCTAVES if upper_first else _LOW_OCTAVES,
        instrument=scoring.assignments[lead], fragment=False)
    answer = head_line(
        cell=_extend(cell=cell, span=slot.end - slot.start - delay, direction=1 if upper_first else -1),
        key=slot.local_key, degree=anchor, onset=slot.start + delay,
        octaves=_LOW_OCTAVES if upper_first else _HIGH_OCTAVES,
        instrument=scoring.assignments[follow], fragment=False)
    return {lead: statement + (_overlap(answer=answer, slot=slot, above=upper_first),), follow: answer}
