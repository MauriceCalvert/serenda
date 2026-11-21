"""Plan an exposed chromatic descent between tones of the opening chord."""

from common.constants import FIGURAL_CHROMATIC_MAX_DURATION, VALID_DURATIONS
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import HarmonicSlot, Instrument
from common.domain_chordal import Line
from composition_model.manual_pedal_opening import chord_stack

_MANUAL_OCTAVES = (4, 3, 5)


def chromatic_descent(*, slot: HarmonicSlot, instrument: Instrument) -> Line:
    """Fill the fall from octave to fifth by semitone and broaden its landing."""
    for octave in _MANUAL_OCTAVES:
        root, _, fifth = chord_stack(slot, octave)
        top = root + PIECE_OCTAVE_SEMITONES
        if instrument.sounding_low <= fifth < top <= instrument.sounding_high:
            break
    else:
        assert False, f"chromatic descent in {slot.local_key} cannot fit {instrument.name}"
    pitches = tuple(range(top, fifth - 1, -1))
    span = slot.end - slot.start
    travel = len(pitches) - 1
    pulse = max(d for d in VALID_DURATIONS if d <= FIGURAL_CHROMATIC_MAX_DURATION
                and span - travel * d >= d and span - travel * d in VALID_DURATIONS)
    return tuple((slot.start + i * pulse, span - travel * pulse if i == travel else pulse, pitch)
                 for i, pitch in enumerate(pitches))
