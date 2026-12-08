"""The Fantasia's arrangement seats each part in its OWN actuator's compass, not its body's union."""

from fractions import Fraction

from common.domain import Note
from common.section_parts import section_parts
from composition_model.sectional_arrangement import _seat_line
from driver_scoring import scoring_from_formation
from mix.consort_loader import load_consort_binding

_SIXTEENTH = Fraction(1, 16)


def check_organ_pedal_line_is_seated_inside_the_pedalboard() -> None:
    """A line the manuals' union holds (48..64) but the pedalboard does not (36..62): the old union seat kept
    the 64 and the range guard refused it (Fantasia in C, seed 9211)."""
    scoring = scoring_from_formation(load_consort_binding("organ", voice_count=4, layout="toccata"))
    pedal = section_parts(scoring=scoring).foundation
    inst = scoring.assignments[pedal]
    assert inst.sounding_high < 64 <= scoring.voice_compass()[pedal][1], (
        "the fixture needs a pedal narrower than its body's union")
    pitches = (48, 52, 55, 60, 64, 60, 55, 52)
    line = [Note(pitch=p, onset=i * _SIXTEENTH, duration=_SIXTEENTH, voice=0, degree=1)
            for i, p in enumerate(pitches)]
    seated = _seat_line(notes=line, voice=pedal, scoring=scoring)
    assert [n.pitch % 12 for n in seated] == [p % 12 for p in pitches]
    assert all(inst.sounding_low <= n.pitch <= inst.sounding_high for n in seated), [n.pitch for n in seated]
