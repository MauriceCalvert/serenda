"""The listener-fault ledger (subject_generator.subject_faults; subject_quality_first.md P1(d)): one boolean per
sentence a listener said of a real row. The named rows are those sentences' own subjects, as pitch levels (level 0
= the opening note), so a flag that misses its own evidence is a broken predicate."""
from fractions import Fraction

from common.constants import LIBRARY_LINE_RESTRIKE_MAX, SEQUENCE_STATEMENTS_MAX
from subject_generator.subject_faults import FAULT_LEDGER, stored_fault_disagreements, subject_faults

# (row, pitch levels, the flags its listener's sentences predict) -- subject_quality_first.md P1 "Prediction".
_NAMED: tuple[tuple[str, list[int], tuple[str, ...]], ...] = (
    ("prize_C_10_20", [0, 2, 1, 2, 2, 2, 2], ("restruck", "within_a_third", "one_pitch_half")),
    ("prize_C_42_09", [0, 0, 4, 4, -2, -2, 2, 2, 2, 0], ("restruck",)),
    ("prize_Am_42_57", [0, 0, 4, 4, -2, -2, 2, 2, 2, 0], ("restruck",)),
    ("prize_C_82_00", [0, 1, 2, -2, -1, 0, -4, -3, -2, 5, 7], ("sequenced_thrice",)),
    ("subject_C_0_24", [0, 1, 2, 1, 0, 0, 0], ("restruck", "within_a_third", "one_pitch_half")),
    ("prize_C_10_555", [0, -1, 0, 2, 2, 2], ("restruck", "one_pitch_half")),
)
# The operator's "lovely" 004 (its cell stated twice) and the blind read's favourite: no fault.
_CLEAN: tuple[tuple[str, list[int]], ...] = (
    ("prize_C_67_2641", [0, 1, 2, -2, -1, 0, 2]),
    ("prize_Am_71_05", [0, 1, 2, 3, 4, -1, 0]),
)


def check_each_named_row_carries_exactly_its_predicted_flags() -> None:
    """MUST-REJECT: every row a listener named is flagged, with exactly the flags its sentences predict."""
    for stem, levels, flags in _NAMED:
        assert subject_faults(pitch_levels=levels, alteration=None) == flags, stem


def check_the_liked_rows_carry_no_flag() -> None:
    """MUST-PASS: the rows the operator and Bob liked are fault-free."""
    for stem, levels in _CLEAN:
        assert subject_faults(pitch_levels=levels, alteration=None) == (), stem


def check_the_ambitus_boundary() -> None:
    """A line that reaches a fourth (3 diatonic steps) leaves the third; one that spans 2 steps never does."""
    assert "within_a_third" not in subject_faults(pitch_levels=[0, 1, 2, 3, 2, 1, 0], alteration=None)
    assert "within_a_third" in subject_faults(pitch_levels=[0, 1, 2, 1, 2, 1, 0], alteration=None)


def check_the_one_pitch_boundary() -> None:
    """3 of 7 notes on one pitch is under half; 4 of 8 is half, and flags."""
    assert "one_pitch_half" not in subject_faults(pitch_levels=[0, 1, 0, 3, 0, 5, 4], alteration=None)
    assert "one_pitch_half" in subject_faults(pitch_levels=[0, 1, 0, 3, 0, 5, 0, 4], alteration=None)


def check_one_pitch_is_a_level_and_an_alteration() -> None:
    """G and G-sharp are two pitches: a line alternating them is neither restruck nor one pitch on half."""
    faults = subject_faults(pitch_levels=[4, 4, 5, 4, 4, 2, 0, 4], alteration=[0, 1, 0, 1, 0, 0, 0, 1])
    assert "restruck" not in faults and "one_pitch_half" not in faults


def check_the_restrike_and_sequence_bounds_are_the_ruled_constants() -> None:
    """One re-strike passes and two flag; a cell stated twice passes and three times flags."""
    assert LIBRARY_LINE_RESTRIKE_MAX == 1 and SEQUENCE_STATEMENTS_MAX == 2
    assert "restruck" not in subject_faults(pitch_levels=[0, 0, 2, 4, 3, 1, 5], alteration=None)
    assert "restruck" in subject_faults(pitch_levels=[0, 0, 2, 4, 4, 1, 5], alteration=None)


def check_the_ledger_is_complete_and_ordered() -> None:
    """Every entry has an id, a sentence, a source and a bound; ids are unique; results come in ledger order."""
    ids = [fault.id for fault in FAULT_LEDGER]
    assert ids == ["restruck", "within_a_third", "one_pitch_half", "sequenced_thrice"]
    for fault in FAULT_LEDGER:
        assert fault.id and fault.sentence and fault.source, fault
        assert isinstance(fault.bound, (int, Fraction)) and fault.bound > 0, fault
    bounds = {fault.id: fault.bound for fault in FAULT_LEDGER}
    assert bounds["restruck"] == LIBRARY_LINE_RESTRIKE_MAX and bounds["sequenced_thrice"] == SEQUENCE_STATEMENTS_MAX


def check_stored_fault_disagreements() -> None:
    """A stored judgement a live recount gives is silent; a wrong one, a missing one and an UNKNOWN id are each
    reported, by stem."""
    rows = [
        {"stem": "agrees", "subject_pitch_levels": [0, 0, 4, 4, -2, -2, 2, 2, 2, 0], "faults": ["restruck"]},
        {"stem": "clean", "subject_pitch_levels": [0, 1, 2, 3, 4, -1, 0], "faults": []},
        {"stem": "wrong", "subject_pitch_levels": [0, 1, 2, 3, 4, -1, 0], "faults": ["restruck"]},
        {"stem": "unstored", "subject_pitch_levels": [0, 1, 2, 3, 4, -1, 0]},
        {"stem": "retired", "subject_pitch_levels": [0, 0, 4, 4, -2, -2, 2, 2, 2, 0],
         "faults": ["restruck", "hammered_twice"]},
    ]
    reported = stored_fault_disagreements(rows=rows)
    assert [line.split(":")[0] for line in reported] == ["wrong", "unstored", "retired"]
    assert "hammered_twice" in reported[2] and "new id" in reported[2]
