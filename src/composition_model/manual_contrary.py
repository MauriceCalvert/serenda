"""Two manuals widen in contrary motion over a shared harmony."""

from fractions import Fraction
from itertools import accumulate, cycle, islice, pairwise

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import GestureCell, HarmonicSlot, Scoring
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_pedal_opening import chord_stack

_CONSONANCES = frozenset({0, 3, 4, 7, 8, 9})
_ATTACKS_BEFORE_ARRIVAL = 3


def expand_manuals(*, slot: HarmonicSlot, cell: GestureCell, parts: SectionParts, scoring: Scoring) -> dict[int, Line]:
    """Climb the triad in one manual as the other descends, then hold the outer interval."""
    root, third, fifth = chord_stack(slot, 4)
    octave = PIECE_OCTAVE_SEMITONES
    upper = (root, third, fifth, root + octave)
    lower = (third - octave, root - octave, fifth - octave * 2, third - octave * 2)
    assert all(a < b for a, b in pairwise(upper)) and all(a > b for a, b in pairwise(lower)), (
        "both lines must open out at every attack")
    assert all((high - low) % octave in _CONSONANCES for high, low in zip(upper, lower, strict=True)), (
        f"{slot.local_key} {slot.numeral}: contrary dyads must be consonant")
    rhythm = tuple(islice(cycle(cell.durations), _ATTACKS_BEFORE_ARRIVAL))
    durations = rhythm + (slot.end - slot.start - sum(rhythm, Fraction(0)),)
    onsets = tuple(accumulate(durations, initial=slot.start))[:-1]
    voices = {parts.lead: upper, parts.inner[-1]: lower}
    for part, pitches in voices.items():
        instrument = scoring.assignments[part]
        assert all(instrument.sounding_low <= pitch <= instrument.sounding_high for pitch in pitches), (
            f"{instrument.name}: contrary line {pitches} exceeds the manual compass")
    return {part: tuple(zip(onsets, durations, pitches, strict=True)) for part, pitches in voices.items()}
