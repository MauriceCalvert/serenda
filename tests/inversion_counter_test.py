"""#0368: an inversion entry sets a free counter-line against the inverted subject, never the countersubject.

The countersubject was built for the upright subject; against the inverted one it moved largely parallel (Bob: 7ths
and 9ths rubbing a step apart, and parallel octaves at every inversion bar of invention G/1). Bach sets free
counterpoint there. The counter-line is constructed against the inverted subject and certified at the octave, so the
fixtures check it is that, that it is one line for every key of a mode, and that the countersubject itself fails the
certification it passes -- the combination the old entry sounded.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import GeneratedSubjectPair, SubjectZones
from counterpoint.certify import invertibility_profile
from counterpoint.inversion_counter import CounterLine, inversion_counter, inverted_subject_degrees
from planner.entry_planner_lines import _line_for_voice

_E: Fraction = Fraction(1, 8)
_S: Fraction = Fraction(1, 16)
_OCTAVE: int = 8


def _pair(home_key: str) -> GeneratedSubjectPair:
    """subject_Am_2_206's subject (the line frame row the seed-1000 minor inventions draw), with the countersubject
    that row carried before #0463."""
    return GeneratedSubjectPair(
        subject_degrees=[1, 2, 3, 4, 5, 6, 2, 5], subject_durations=[_E, _E, _E, _E, _E, _E, _S, Fraction(3, 16)],
        answer_degrees=[5, 6, 7, 1, 2, 3, 6, 2], answer_durations=[_E, _E, _E, _E, _E, _E, _S, Fraction(3, 16)],
        answer_type="real", cs1_degrees=[6, 5, 6, 7, 3, 4, 3],
        cs1_durations=[Fraction(3, 8), _E, Fraction(1, 4), _S, _S, _S, _S], cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=[0, 1, 2, 3, 4, 5, 1, 4], cs1_pitch_levels=[0, -1, 0, 1, 4, 5, 4],
        cs2_pitch_levels=None, zones=SubjectZones(kopfmotiv_end=6, fortspinnung_end=7, kadenz_end=8, codetta_end=None),
        home_key=home_key, metre=(4, 4))


def check_the_counter_line_is_certified_against_the_inverted_subject() -> None:
    pair: GeneratedSubjectPair = _pair("Am")
    line: CounterLine | None = inversion_counter(pair)
    assert line is not None, "a subject the line frame certified must admit a counter-line against its inversion"
    assert sum(line.durations, Fraction(0)) == sum(pair.subject_durations, Fraction(0))
    against: GeneratedSubjectPair = GeneratedSubjectPair(
        subject_degrees=inverted_subject_degrees(pair.subject_degrees), subject_durations=pair.subject_durations,
        answer_degrees=pair.subject_degrees, answer_durations=pair.subject_durations, answer_type="octave",
        cs1_degrees=list(line.degrees), cs1_durations=list(line.durations), cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=[-pl for pl in pair.subject_pitch_levels], cs1_pitch_levels=list(line.pitch_levels),
        cs2_pitch_levels=None, zones=pair.zones, home_key="Am", metre=pair.metre)
    assert _OCTAVE in invertibility_profile(against).distances


def check_the_countersubject_is_not_what_the_inversion_is_set_against() -> None:
    """The teeth: the countersubject against the inverted subject is the uncertified combination the old entry
    sounded, and the planner no longer hands it to the counter voice."""
    pair: GeneratedSubjectPair = _pair("Am")
    old: GeneratedSubjectPair = GeneratedSubjectPair(
        subject_degrees=inverted_subject_degrees(pair.subject_degrees), subject_durations=pair.subject_durations,
        answer_degrees=pair.subject_degrees, answer_durations=pair.subject_durations, answer_type="octave",
        cs1_degrees=pair.cs1_degrees, cs1_durations=pair.cs1_durations, cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=[-pl for pl in pair.subject_pitch_levels], cs1_pitch_levels=pair.cs1_pitch_levels,
        cs2_pitch_levels=None, zones=pair.zones, home_key="Am", metre=pair.metre)
    assert _OCTAVE not in invertibility_profile(old).distances, (
        "precondition: the countersubject must fail against the inverted subject, or this fixture has no teeth")
    degrees, pitch_levels = _line_for_voice(treatment="inversion", pair=pair, voice_is_lead=False)
    line: CounterLine | None = inversion_counter(pair)
    assert line is not None and (degrees, pitch_levels) == (list(line.degrees), list(line.pitch_levels))
    assert (degrees, pitch_levels) != (pair.cs1_degrees, pair.cs1_pitch_levels)


def check_one_line_for_every_key_of_a_mode() -> None:
    assert inversion_counter(_pair("Am")) == inversion_counter(_pair("Dm")) == inversion_counter(_pair("Gm"))
