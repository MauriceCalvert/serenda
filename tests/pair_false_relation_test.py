"""#0463: a library pair must not sound one letter in two spellings at the same moment.

`subject_Am_2_206` (the line frame's row every seed-1000 minor invention drew) sounds the subject's natural 6th (F)
against the countersubject's raised 6th (F#) at beat 3.5. The pair gates judged it on PAIR_GATE_HARD_KINDS through a
grid-free check_piece, which has no false-relation law, so it was certified and promoted. Bach sounds a letter in two
spellings together in 2 of 54 expositions and within a bar, not together, in 35% of minor ones: so the same-moment
clash is refused and the in-bar one is not.
"""
from __future__ import annotations

from fractions import Fraction

from counterpoint.false_relation import FAULT_KIND, simultaneous_false_relations
from subject_generator.subject_dcp_statement_gate import realise_statement_notes

_E: Fraction = Fraction(1, 8)
_S: Fraction = Fraction(1, 16)
_SUBJECT_DEGREES: list[int] = [1, 2, 3, 4, 5, 6, 2, 5]
_SUBJECT_DURATIONS: list[Fraction] = [_E, _E, _E, _E, _E, _E, _S, Fraction(3, 16)]
_SUBJECT_LEVELS: list[int] = [0, 1, 2, 3, 4, 5, 1, 4]
_CS_DEGREES: list[int] = [6, 5, 6, 7, 3, 4, 3]
_CS_DURATIONS: list[Fraction] = [Fraction(3, 8), _E, Fraction(1, 4), _S, _S, _S, _S]
_CS_LEVELS: list[int] = [0, -1, 0, 1, 4, 5, 4]
_CS_RAISED: list[int] = [0, 0, 1, 1, 0, 0, 0]


def _statement(cs_alteration: list[int] | None, cs_durations: list[Fraction] = _CS_DURATIONS) -> list:
    return realise_statement_notes(
        subject_degrees=_SUBJECT_DEGREES, subject_durations=_SUBJECT_DURATIONS,
        subject_pitch_levels=_SUBJECT_LEVELS, cs_degrees=_CS_DEGREES, cs_durations=cs_durations,
        cs_pitch_levels=_CS_LEVELS, key="Am", metre=(4, 4), cs_alteration=cs_alteration)


def check_the_row_that_sounds_f_against_f_sharp_is_refused() -> None:
    faults = simultaneous_false_relations(_statement(_CS_RAISED))
    assert [f.kind for f in faults] == [FAULT_KIND], faults
    assert faults[0].onset == Fraction(5, 8), f"the clash is where F enters over the held F#: {faults[0].onset}"


def check_the_same_lines_spelled_natural_pass() -> None:
    assert simultaneous_false_relations(_statement(None)) == []


def check_an_in_bar_false_relation_that_does_not_sound_together_passes() -> None:
    """The countersubject's raised 6th ends before the subject's natural 6th begins: Bach's ordinary in-bar cross
    relation, not refused. The raised 6th is shortened to an eighth, a rest-free respelling of the same bar."""
    durations: list[Fraction] = [Fraction(3, 8), _E, _E, _E + _S, _S, _S, _S]
    notes = _statement(_CS_RAISED, durations)
    f_sharp = [n for n in notes if n.voice == 1 and n.degree == 6 and n.pitch % 12 == 6]
    f_natural = [n for n in notes if n.voice == 0 and n.degree == 6]
    assert f_sharp and f_natural and f_sharp[0].onset + f_sharp[0].duration <= f_natural[0].onset, (
        "precondition: the F# must end before the F, or this fixture tests the same-moment case")
    assert simultaneous_false_relations(notes) == []

