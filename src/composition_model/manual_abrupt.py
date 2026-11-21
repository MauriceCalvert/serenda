"""Plan a closely staggered entry with an independent pedal counterline."""

from fractions import Fraction

from common.constants_piece import PIECE_CONSONANT_SEMITONE_CLASSES, PIECE_OCTAVE_SEMITONES
from common.domain import GestureCell, HarmonicSlot, Instrument, Scoring
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_imitation import running_imitation_bar
from theory.grid_harmony import natural_scale_pcs


ABRUPT_ENTRY_BARS = 2


def _consonant(low: int, high: int) -> bool:
    return (high - low) % PIECE_OCTAVE_SEMITONES in PIECE_CONSONANT_SEMITONE_CLASSES  # lawcheck: L028 interval class


def _pedal_pitches(
    *, instrument: Instrument, scale: tuple[int, ...], lead: Line, reply: Line,
    start: Fraction, end: Fraction,
) -> tuple[int, ...]:
    sounding = tuple(p for o, d, p in lead if o < end and o + d > start) + tuple(n[2] for n in reply)
    ceiling = min(instrument.sounding_high, min(sounding) - 1)
    return tuple(p for p in range(instrument.sounding_low, ceiling + 1)
                 if p % PIECE_OCTAVE_SEMITONES in scale and all(_consonant(p, q) for q in sounding))


def _pedal_entry(*, slot: HarmonicSlot, instrument: Instrument, lead: Line, reply: Line) -> Line:
    """Seat slower counter-motion against pairs of attacks in the answering line."""
    scale = natural_scale_pcs(slot.local_key)
    group_size = min(2, len(reply) // 2)
    opening, following = reply[:group_size], reply[group_size:2 * group_size]
    groups = (opening, following)
    prior = instrument.sounding_low
    line = []
    for group in groups:
        start = group[0][0]
        options = tuple((end, p) for size in range(1, len(group) + 1)
                        for end in (group[size - 1][0] + group[size - 1][1],)
                        for p in _pedal_pitches(instrument=instrument, scale=scale,
                                                lead=lead, reply=group[:size], start=start, end=end))
        assert options, "the pedal has no consonant seat below the manual reply"
        close = max(end for end, _ in options)
        candidates = [p for end, p in options if end == close]
        pitch = min(candidates, key=lambda p: (
            bool(line) and p == prior,
            p % PIECE_OCTAVE_SEMITONES not in slot.chord_pcs,
            abs(p - prior),
        ))
        line.append((start, close - start, pitch))
        prior = pitch
    return tuple(line)


def abrupt_entry_bar(
    *, slot: HarmonicSlot, cell: GestureCell, degree: int, parts: SectionParts, scoring: Scoring, index: int,
) -> dict[int, Line]:
    statement = GestureCell(intervals=cell.intervals[:1], durations=cell.durations[:2]) if index == 0 else cell
    voices = running_imitation_bar(slot=slot, cell=statement, degree=degree, index=index,
                                   delay=sum(statement.durations, Fraction(0)), parts=parts, scoring=scoring)
    upper, lower = parts.lead, parts.inner[-1]
    lead, reply = (upper, lower) if index == 0 else (lower, upper)
    pedal = _pedal_entry(slot=slot, instrument=scoring.assignments[parts.foundation],
                         lead=voices[lead], reply=voices[reply])
    voices[parts.foundation] = pedal
    return voices
