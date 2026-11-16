"""Every weave's block and final gates admit the piece standard's cadence-scoped kinds (masked resolution, unprepared
dissonance, the exposed 2nd over a sustain) off its interior cadences (`weave_gate.relaxed_kinds`: fugue4 step 5,
2026-10-03; the three-part weaves since 2026-10-06), and the whole-surface edits stay strict on what they add
(`weave_gate.standing_faults`).

Must-reject first (E007): a relaxed fault inside an interior cadence is refused; the parallels, the range and the
literal repeat are never relaxed; a gate passed no relaxation (the two-voice generation gates) refuses it everywhere.
"""
from fractions import Fraction

from common.constants_piece import FULL_MIDI_RANGE, PIECE_CADENCE_SILENT_OFF_KINDS
from common.domain import Note
from weave.weave_dwell import _home_groups
from weave.weave_gate import cheapest_first, clean_tier, gate_faults, relaxed_kinds, standing_faults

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
    assert _MASKED in _kinds(relaxed=relaxed_kinds(), cadences=((Fraction(0), Fraction(1)),))


def check_a_gate_passed_no_relaxation_refuses_it_everywhere() -> None:
    assert _MASKED in _kinds()


def check_a_weave_admits_it_off_a_cadence() -> None:
    assert _MASKED not in _kinds(relaxed=relaxed_kinds(), cadences=((Fraction(1), Fraction(2)),))


def check_only_the_cadence_scoped_kinds_relax() -> None:
    relaxed = relaxed_kinds()
    assert relaxed == PIECE_CADENCE_SILENT_OFF_KINDS | {"exposed_second_over_sustain"}
    assert not relaxed & {"parallel_perfect", "range", "literal_repeat"}


def _fifths() -> list[Note]:
    """Parallel fifths, G4/C4 to A4/D4 in crotchets: never relaxed."""
    return [_n(67, Fraction(0), _Q, 0), _n(69, _Q, _Q, 0), _n(60, Fraction(0), _Q, 1), _n(62, _Q, _Q, 1)]


def _thirds_to_sixth() -> list[Note]:
    """E4/C4 to F4/A3 in contrary motion: clean strict."""
    return [_n(64, Fraction(0), _Q, 0), _n(65, _Q, _Q, 0), _n(60, Fraction(0), _Q, 1), _n(57, _Q, _Q, 1)]


def check_a_context_free_read_refuses_a_fault_no_relaxation_admits() -> None:
    assert clean_tier(notes=_fifths(), metre=_METRE, compass=_COMPASS) is None


def _exposed_second() -> list[Note]:
    """D4 struck over a held C4 leaps away to G4: an exposed 2nd over a sustain (and its masked resolution), both
    relaxed kinds -- clean only as the block gate reads it off a cadence."""
    return [_n(64, Fraction(0), _Q, 0), _n(62, _Q, _Q, 0), _n(67, 2 * _Q, _Q, 0), _n(60, Fraction(0), 3 * _Q, 1)]


def check_a_relaxed_only_fault_costs_the_dearer_tier() -> None:
    assert clean_tier(notes=_exposed_second(), metre=_METRE, compass=_COMPASS) == 1


def check_a_relaxed_fault_beside_an_unrelaxed_one_is_refused() -> None:
    assert clean_tier(notes=_masked(), metre=_METRE, compass=_COMPASS) is None   # its struck 2nd is never relaxed


def check_a_strict_clean_surface_costs_the_cheapest_tier() -> None:
    assert clean_tier(notes=_thirds_to_sixth(), metre=_METRE, compass=_COMPASS) == 0


def check_a_table_ranks_its_tiers_cheapest_first_and_cuts_none_admitted() -> None:
    assert cheapest_first([("a", 1), ("b", None), ("c", 0), ("d", 1), ("e", 0)]) == ["c", "e", "a", "d"]
    assert cheapest_first([("a", 1), ("b", None), ("d", 1)]) == ["a", "d"]
    assert cheapest_first([("b", None)]) == []
    assert cheapest_first([]) == []


def check_a_support_tries_its_home_window_first_in_order() -> None:
    assert _home_groups([60, 72, 64, 70], (64, 71)) == ([64, 70], [60, 72])
    assert _home_groups([60, 72], None) == ([60, 72],)


def check_an_edit_may_leave_an_admitted_fault_standing() -> None:
    assert _MASKED in {k[0] for k in standing_faults(notes=_masked(), metre=_METRE, compass=_COMPASS)}
