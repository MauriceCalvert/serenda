"""Seat the upper gestures over the ground's already fixed sounding pitches."""

from itertools import pairwise, product

from common.domain_chordal import Line
from common.domain_instrument import Instrument
from theory.stack_seat import octave_shifts_in_compass


def _within(line: Line, instrument: Instrument) -> bool:
    return all(instrument.in_range(pitch=pitch) for _, _, pitch in line)


def _seats(line: Line, instrument: Instrument) -> list[Line]:
    """One octave representative for each figure pitch, shared by its repetitions."""
    pitches = tuple(dict.fromkeys(pitch for _, _, pitch in line))
    compass = (instrument.sounding_low, instrument.sounding_high)
    choices = [tuple(pitch + shift for shift in octave_shifts_in_compass(pitches=[pitch], compass=compass)
                     if instrument.in_range(pitch=pitch + shift))
               for pitch in pitches]
    seats: list[Line] = []
    for notes in product(*choices):
        mapping = dict(zip(pitches, notes, strict=True))
        seats.append(tuple((onset, duration, mapping[pitch]) for onset, duration, pitch in line))
    return seats


def _overlap(lead: Line, inner: Line) -> tuple[tuple[int, int], ...]:
    return tuple((hi, lo) for a, d, hi in lead for b, e, lo in inner if a < b + e and b < a + d)


def _shape_changes(*, line: Line, source: Line) -> int:
    return sum((b[2] - a[2]) * (d[2] - c[2]) < 0
               for (a, b), (c, d) in zip(pairwise(line), pairwise(source), strict=True))


def seat_manuals(*, upper: Line, inner: Line, bass: int,
                 upper_instrument: Instrument, inner_instrument: Instrument) -> tuple[Line, Line]:
    """Realise the gesture's preferred register in the actual two players' compasses.

    Distinct parts and the written contour rank the admissible octave placements.
    Chord members, rhythm, sustained support and the ground remain the plan's own.
    """
    def rank(pair: tuple[Line, Line]) -> tuple[int, int, int]:
        lead, middle = pair
        meetings = sum(pitch <= bass for line in pair for _, _, pitch in line)
        meetings += sum(hi <= lo for hi, lo in _overlap(lead, middle))
        changes = _shape_changes(line=lead, source=upper) + _shape_changes(line=middle, source=inner)
        shift = sum(abs(note[2] - target[2]) for line, original in zip(pair, (upper, inner), strict=True)
                    for note, target in zip(line, original, strict=True))
        return meetings, changes, shift

    if _within(upper, upper_instrument) and _within(inner, inner_instrument) and rank((upper, inner)) == (0, 0, 0):
        return upper, inner
    choices = tuple(product(_seats(upper, upper_instrument), _seats(inner, inner_instrument)))
    assert choices, f"Ground variation has no upper-voice seat for {upper_instrument.name} and {inner_instrument.name} above MIDI {bass}."
    return min(choices, key=rank)
