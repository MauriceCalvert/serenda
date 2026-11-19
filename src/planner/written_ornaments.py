"""Written-out keyboard figures for a selected host. Placement is a separate policy."""

from dataclasses import replace
from fractions import Fraction

from common.constants_cadence import ORNAMENT_TRILL
from common.domain import HarmonicGrid, HarmonicSlot, Note
from output.ornament_realise import lower_auxiliary, realise_ornaments, realise_turn, turn_attack_duration, upper_auxiliary
from theory.grid_harmony import natural_scale_pcs, slot_at

_CRUSH: Fraction = Fraction(1, 64)
_SLIDE_UNIT: Fraction = Fraction(1, 32)
_SCALE_DEGREES: int = 7
_PITCH_CLASSES: int = 12
_SLIDE_MIN_STEP: int = 1
_SLIDE_MAX_STEP: int = 2
_TERMINATED_MIN_ATTACKS: int = 6
_DOTTED_VALUE_NUMERATOR: int = 3
_DOTTED_LEAN: Fraction = Fraction(2, 3)
_SIMPLE_LEAN: Fraction = Fraction(1, 2)
_SPRINGER_TAIL: Fraction = Fraction(1, 16)


def _slot(host: Note, grid: HarmonicGrid) -> HarmonicSlot:
    slot = slot_at(grid=grid, onset=host.onset)
    assert host.ornament is None and not host.grip, "a written ornament needs an unsigned single note"
    assert host.onset + host.duration <= slot.end, "a written ornament must fit one harmonic slot"
    assert all((value / _CRUSH).denominator == 1 for value in (host.onset, host.duration)), (
        "a written ornament host must lie on the 64th-note engraving grid")
    return slot


def delayed_turn(host: Note, grid: HarmonicGrid) -> list[Note]:
    """Hold the main note for half the host, then turn within the remaining half."""
    slot = _slot(host, grid)
    hold = host.duration / 2
    assert (turn_attack_duration(hold) / _CRUSH).denominator == 1, (
        "a delayed turn must fit its four attacks on the 64th-note engraving grid")
    retained = replace(host, duration=hold, local_key=slot.local_key)
    tail = replace(retained, onset=host.onset + hold)
    return [retained, *realise_turn(tail, grid)]


def trill_with_termination(host: Note, grid: HarmonicGrid) -> list[Note]:
    """End an upper-start trill with lower auxiliary and main note."""
    slot = _slot(host, grid)
    attacks = realise_ornaments(notes=[replace(host, ornament=ORNAMENT_TRILL)], grid=grid)
    assert len(attacks) >= _TERMINATED_MIN_ATTACKS, "a terminated trill needs four attacks before its ending"
    lower, degree = lower_auxiliary(host, slot)
    attacks[-2] = replace(attacks[-2], pitch=lower, degree=degree)
    return [replace(attack, local_key=slot.local_key) for attack in attacks]


def ascending_slide(host: Note, grid: HarmonicGrid) -> list[Note]:
    """Approach the main note through two ascending diatonic 32nds."""
    slot = _slot(host, grid)
    assert host.duration > 2 * _SLIDE_UNIT, "a slide needs time for both pickups and the main note"
    lower, lower_degree = lower_auxiliary(host, slot)
    first_degree = (lower_degree - 2) % _SCALE_DEGREES + 1
    pc = natural_scale_pcs(key=slot.local_key)[first_degree - 1]
    step = (lower - pc - int(pc in slot.raised_natural_pcs)) % _PITCH_CLASSES
    assert _SLIDE_MIN_STEP <= step <= _SLIDE_MAX_STEP, "the slide must ascend by two scale steps"
    main = replace(host, local_key=slot.local_key)
    return [
        replace(main, pitch=lower - step, degree=first_degree, duration=_SLIDE_UNIT),
        replace(main, pitch=lower, degree=lower_degree, onset=host.onset + _SLIDE_UNIT, duration=_SLIDE_UNIT),
        replace(main, onset=host.onset + 2 * _SLIDE_UNIT, duration=host.duration - 2 * _SLIDE_UNIT),
    ]


def acciaccatura(host: Note, grid: HarmonicGrid) -> list[Note]:
    """Write a measured, on-beat upper crush before the main note."""
    slot = _slot(host, grid)
    assert host.duration > _CRUSH, "an acciaccatura needs time for both the crush and the main note"
    main = replace(host, local_key=slot.local_key)
    return [
        replace(main, pitch=upper_auxiliary(host, slot), degree=host.degree % _SCALE_DEGREES + 1, duration=_CRUSH),
        replace(main, onset=host.onset + _CRUSH, duration=host.duration - _CRUSH),
    ]

def long_appoggiatura(host: Note, grid: HarmonicGrid, *, from_below: bool) -> list[Note]:
    """Lean on the on-beat auxiliary for half a simple value or two thirds of a dotted value."""
    slot = _slot(host, grid)
    duration = Fraction(host.duration)
    dotted = duration.numerator == _DOTTED_VALUE_NUMERATOR
    lean = duration * (_DOTTED_LEAN if dotted else _SIMPLE_LEAN)
    assert (lean / _CRUSH).denominator == 1, "the appoggiatura split must fit the 64th-note engraving grid"
    pitch, degree = (
        lower_auxiliary(host, slot)
        if from_below else (upper_auxiliary(host, slot), host.degree % _SCALE_DEGREES + 1)
    )
    main = replace(host, local_key=slot.local_key)
    return [
        replace(main, pitch=pitch, degree=degree, duration=lean),
        replace(main, onset=host.onset + lean, duration=duration - lean),
    ]


def springer(host: Note, grid: HarmonicGrid, *, destination: Note) -> list[Note]:
    """Use the last sixteenth of the host to step toward the following note."""
    slot = _slot(host, grid)
    end = host.onset + host.duration
    assert destination.voice == host.voice and destination.onset == end, (
        "a Springer requires an immediately following destination in the same voice")
    assert host.duration > _SPRINGER_TAIL, "a Springer needs time for its main note and tail"
    ascending = destination.pitch > host.pitch
    pitch, degree = (
        (upper_auxiliary(host, slot), host.degree % _SCALE_DEGREES + 1)
        if ascending else lower_auxiliary(host, slot)
    )
    step = destination.pitch - pitch if ascending else pitch - destination.pitch
    assert _SLIDE_MIN_STEP <= step <= _SLIDE_MAX_STEP, "a Springer must step into its destination"
    main = replace(host, duration=host.duration - _SPRINGER_TAIL, local_key=slot.local_key)
    return [main, replace(main, pitch=pitch, degree=degree, onset=end - _SPRINGER_TAIL,
                          duration=_SPRINGER_TAIL)]
