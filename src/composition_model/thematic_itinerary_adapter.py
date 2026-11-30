"""Transport a certified score fragment onto the itinerary's compound-beat clock."""
from fractions import Fraction

from common.domain_model_parts import PITCH_CLASSES
from common.domain_thematic_itinerary import GestureTone, ItineraryLine
from common.note_event import NoteEvent
from composition_model.thematic_itinerary_gestures import tones
from composition_model.thematic_itinerary_seating import Seating
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_of_midi, diatonic_pos_to_midi, parse_key


def transport(events: tuple[NoteEvent, ...], key: str, degree: int, clock: Fraction, *,
              mirror: bool = False, limit: Fraction | None = None) -> tuple[int, tuple[GestureTone, ...]]:
    root, mode = parse_key(key)
    scale = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    positions = [diatonic_pos_of_midi(midi=e.pitch, root_pc=0, scale=MAJOR_SCALE_ST) for e in events]
    assert all(pos is not None for pos in positions), "The reference material must be diatonic in C"
    first = positions[0]
    assert first is not None
    midi: list[int] = []
    for pos in positions:
        assert pos is not None
        shifted = (2 * first - pos if mirror else pos) + degree - 1
        midi.append(diatonic_pos_to_midi(shifted, root, scale))
    lengths = [(e.onset * clock, e.duration * clock, pitch - midi[0]) for e, pitch in zip(events, midi, strict=True)]
    if limit is not None:
        lengths = [(t, min(length, limit - t), p) for t, length, p in lengths if t < limit]
    return midi[0], tones(lengths)


def options(seat: Seating, *, role: str, part: str, start: Fraction, line: tuple[NoteEvent, ...],
            key: str, degree: int, clock: Fraction, speed: Fraction, mirror: bool = False,
            limit: Fraction | None = None, target: int | None = None) -> list[ItineraryLine]:
    midi, gesture = transport(line, key, degree, clock, mirror=mirror, limit=limit)
    return seat.options(role, part, start, midi % PITCH_CLASSES, gesture, speed,
                        target=midi if target is None else target)  # lawcheck: L028 pitch-class fold
