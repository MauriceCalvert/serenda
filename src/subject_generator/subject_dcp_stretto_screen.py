"""A subject-only screen for the grail's strettos, run before any countersubject is solved.

The pair's stretto verdict needs its countersubject (the leader's tail), but its two OVERLAP tests do not: the
direct stretto must also pass against the subject's tonal answer on the bare statements, and the mirror stretto
is judged over the bare subject and its inversion before the tail adds its own verticals. A subject that fails
either on EVERY delay can never earn the device, whatever countersubject it is given, so the sweep drops it here
instead of paying a CP-SAT solve per countersubject draw. The screen is a necessary condition, never the verdict:
the certified pair is still judged in full (`viable_stretto_offsets`)."""
from fractions import Fraction
from itertools import accumulate

from common.domain import Subject
from counterpoint.answer import derive_answer_type, generate_answer
from counterpoint.answer_transposition import answer_alterations
from subject_generator.subject_dcp_stretto import evaluate_stretto_offset
from theory.harmony_degrees import answer_pitch_levels, melodic_inversion


def _delays(subject: Subject) -> list[Fraction]:
    """Every note-onset delay within the first half of the subject, the tight overlap a stretto is."""
    span = sum(subject.durations, Fraction(0))
    return [t for t in accumulate(subject.durations[:-1]) if t <= span / 2]


def _head(subject: Subject) -> int:
    return subject.zones.kopfmotiv_end


def strettos_against_answer(subject: Subject) -> bool:
    """Some delay at which the bare subject strettos viably against its own tonal (or real) answer."""
    degrees, levels, durations = list(subject.degrees), list(subject.pitch_levels), list(subject.durations)
    kind = derive_answer_type(subject_degrees=degrees, subject_pitch_levels=levels, head_len=_head(subject))
    answer, answer_durations = generate_answer(subject_degrees=degrees, subject_pitch_levels=levels,
                                               subject_durations=durations, answer_type=kind, head_len=_head(subject))
    own = None if subject.alteration is None else list(subject.alteration)
    answer_alt = answer_alterations(subject_degrees=degrees, subject_pitch_levels=levels, subject_alteration=own,
                                    answer_type=kind, head_len=_head(subject), key=subject.home_key)
    answer_levels = answer_pitch_levels(subject_degrees=degrees, answer_degrees=answer, subject_pitch_levels=levels)
    return any(evaluate_stretto_offset(
        leader_degrees=degrees, leader_pitch_levels=levels, leader_durations=durations,
        follower_degrees=answer, follower_pitch_levels=answer_levels, follower_durations=list(answer_durations),
        offset=delay, metre=subject.metre, key=subject.home_key, leader_alteration=own,
        follower_alteration=answer_alt).viable for delay in _delays(subject))


def strettos_against_inversion(subject: Subject) -> bool:
    """Some delay at which the bare subject strettos viably against its own melodic inversion."""
    degrees, levels, durations = list(subject.degrees), list(subject.pitch_levels), list(subject.durations)
    inverted, inverted_levels = melodic_inversion(degrees=degrees, pitch_levels=levels, opening_degree=degrees[0])
    own = None if subject.alteration is None else list(subject.alteration)
    return any(evaluate_stretto_offset(
        leader_degrees=degrees, leader_pitch_levels=levels, leader_durations=durations,
        follower_degrees=inverted, follower_pitch_levels=inverted_levels, follower_durations=durations,
        offset=delay, metre=subject.metre, key=subject.home_key, leader_alteration=own,
        follower_alteration=None).viable for delay in _delays(subject))


def may_stretto(subject: Subject, *, filters: dict[str, int]) -> bool:
    """False when the requested direct or mirror stretto is impossible for *subject* on its bare statements."""
    return ((not filters.get("stretto") or strettos_against_answer(subject))
            and (not filters.get("mirror") or strettos_against_inversion(subject)))
