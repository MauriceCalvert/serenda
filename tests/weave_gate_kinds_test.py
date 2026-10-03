"""A four-part weave's block and final gates admit the piece standard's SILENT off-cadence kinds (masked resolution,
unprepared dissonance) off its interior cadences (`weave_gate.relaxed_kinds`, fugue4 step 5, 2026-10-03), and the
whole-surface edits stay strict on what they add (`weave_gate.standing_faults`).

Must-reject first (E007): a relaxed fault inside an interior cadence is refused; the exposed 2nd over a sustain, the
parallels and the range are never relaxed; a weave without a home apex relaxes nothing and keeps nothing standing.
"""
from fractions import Fraction

from common.constants_piece import FULL_MIDI_RANGE, PIECE_CADENCE_SILENT_OFF_KINDS
from common.domain import Note
from weave.weave_gate import gate_faults, relaxed_kinds, standing_faults

_Q: Fraction = Fraction(1, 4)
_E: Fraction = Fraction(1, 8)
_METRE: tuple[int, int] = (4, 4)
_COMPASS = {0: FULL_MIDI_RANGE, 1: FULL_MIDI_RANGE}
_MASKED: str = "masked_resolution"


def _n(pitch: int, onset: Fraction, dur: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=dur, voice=voice, degree=1)


def _masked() -> list[Note]:
    """The bar-16 masked shape (masked_resolution_test): C4 over a sustained B3 leaps an octave to C5, onset 1/4."""
    return [_n(62, Fraction(0), _Q, 0), _n(60, _Q, _E, 0), _n(72, _Q + _E, _Q, 0),
            _n(55, Fraction(0), _Q, 1), _n(59, _Q, _Q, 1)]


def _kinds(**kw) -> set[str]:
    return {f.kind for f in gate_faults(notes=_masked(), metre=_METRE, compass=_COMPASS, **kw)}


def check_a_masked_resolution_inside_an_interior_cadence_is_refused() -> None:
    assert _MASKED in _kinds(relaxed=relaxed_kinds(home_apex=True), cadences=((Fraction(0), Fraction(1)),))


def check_a_weave_without_a_home_apex_refuses_it_everywhere() -> None:
    assert relaxed_kinds(home_apex=False) == frozenset()
    assert _MASKED in _kinds(relaxed=relaxed_kinds(home_apex=False))
    assert _MASKED in _kinds()


def check_the_four_part_weave_admits_it_off_a_cadence() -> None:
    assert _MASKED not in _kinds(relaxed=relaxed_kinds(home_apex=True), cadences=((Fraction(1), Fraction(2)),))


def check_only_the_cadence_scoped_kinds_relax() -> None:
    relaxed = relaxed_kinds(home_apex=True)
    assert relaxed == PIECE_CADENCE_SILENT_OFF_KINDS | {"exposed_second_over_sustain"}
    assert not relaxed & {"parallel_perfect", "range", "literal_repeat"}


def check_an_edit_keeps_nothing_standing_without_a_home_apex() -> None:
    assert standing_faults(home_apex=False, notes=_masked(), metre=_METRE, compass=_COMPASS) == frozenset()
    assert _MASKED in {k[0] for k in standing_faults(home_apex=True, notes=_masked(), metre=_METRE, compass=_COMPASS)}
