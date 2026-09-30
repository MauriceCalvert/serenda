"""Stage D: the second entry -- the tonal answer tail (mutation bounded to the head) and the
countersubject transported to sound cleanly against the answer.

D1: the tonal mutation applies ONLY inside the head; every note after it takes the real step,
and a tonic-opening subject is tonal only when degree 5 sounds in its head (a 1-7-1 neighbour
head is answered real). D2: every second entry is judged as it sounds, the countersubject above the answer (#0391); the transported CS shifts by the answer's per-note
map; and a recipe naming counter_subject_with_answer on a non-answer-clean pair throws.
"""
import dataclasses
from fractions import Fraction

from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from common.domain import GeneratedSubjectPair, SubjectZones
from common.testing.dto_builders import a_pair
from counterpoint.answer import (
    answer_steps,
    derive_answer_type,
    generate_answer,
    transport_line,
)
from counterpoint.certify import answer_profile
from exordium.exordium_recipe_material import resolve_material

_Q9 = [Fraction(1, 4)] * 9


# --- D1: the tonal answer mutates only the head ---------------------------------------

def check_tonal_answer_mutates_only_the_head() -> None:
    """The dominant note in the head answers at the complementary interval; every note AFTER
    the head takes the real fifth. The report's loudest defect: the old code let the boundary
    step run to the whole tail."""
    subject = [1, 5, 3, 2, 1, 2, 3, 2, 1]
    levels = [0, 4, 2, 1, 0, 1, 2, 1, 0]
    assert derive_answer_type(subject, levels) == "tonal"
    answer = generate_answer(subject, levels, _Q9, "tonal")[0]
    assert answer == [5, 1, 7, 6, 5, 6, 7, 6, 5], answer  # only the head's 5 mutates (5->1)


def check_neighbour_head_without_degree_5_is_answered_real() -> None:
    """A 1-7-1 neighbour head (degrees 6/7 but no 5) is answered REAL, not tonal (operator
    ruling 2026-09-02: tonal only when the actual dominant, degree 5, sounds in the head)."""
    subject = [1, 7, 1, 2, 1]
    levels = [0, -1, 0, 1, 0]
    assert derive_answer_type(subject, levels) == "real"
    answer = generate_answer(subject, levels, [Fraction(1, 4)] * 5, "real")[0]
    assert answer == [5, 4, 5, 6, 5], answer   # a uniform fifth, no mutation


# --- D2: transport + the answer-clean verdict -----------------------------------------

def check_real_answer_transport_is_uniform() -> None:
    """A real answer shifts every note by the same fifth, so the transported CS's contour is
    UNCHANGED (only its opening degree wraps) -- it reproduces the certified verticals."""
    subject = [1, 3, 5, 4, 3, 2, 1]
    cs = [5, 4, 3, 4, 5, 6, 5]
    q = [Fraction(1, 4)] * 7
    steps = answer_steps(subject, [0, 2, 4, 3, 2, 1, 0], "real", 2)
    assert steps == [4] * 7, steps
    _deg, _dur, pl = transport_line(cs, q, [c - cs[0] for c in cs], steps)
    assert pl == [c - cs[0] for c in cs], "a uniform shift leaves the contour unchanged"


def check_tonal_head_transport_shifts_only_the_head() -> None:
    """A tonal answer's head takes the boundary shift, the rest the fifth -- so a CS note under
    the mutated head is transported differently from one under the tail."""
    subject = [1, 5, 3, 2, 1, 2, 3, 2, 1]
    steps = answer_steps(subject, [0, 4, 2, 1, 0, 1, 2, 1, 0], "tonal", 2)
    assert steps == [4, 3, 4, 4, 4, 4, 4, 4, 4], steps   # note 1 (the head 5) takes the fourth


def check_a_real_answer_is_judged_with_the_countersubject_above_it() -> None:
    """REJECT (#0391): the second entry is judged as the exposition sounds it, the countersubject ABOVE
    the answer. A countersubject a fourth under a stepping subject becomes parallel FIFTHS once lifted
    over the answer, so the pair is refused although its answer is real -- the former gate judged it
    below and short-circuited every real answer to clean. The same countersubject a sixth under it
    (thirds once lifted) is admitted."""
    q = [Fraction(1, 4)] * 3
    fourths = a_pair(subject_degrees=[1, 2, 3], subject_durations=q, subject_pitch_levels=[0, 1, 2],
                     answer_degrees=generate_answer([1, 2, 3], [0, 1, 2], q, "real")[0], answer_durations=q,
                     cs1_degrees=[5, 6, 7], cs1_durations=q, cs1_pitch_levels=[0, 1, 2],
                     answer_type="real", home_key="C", metre=(4, 4))
    sixths = dataclasses.replace(fourths, cs1_degrees=[3, 4, 5])
    assert answer_profile(fourths) is False
    assert answer_profile(sixths) is True


def check_recipe_throws_on_a_non_answer_clean_pair() -> None:
    """counter_subject_with_answer on a pair whose second entry clashes even transported (not
    answer_clean) is refused before the recipe -- at the sweep and at subject selection, drawn or
    pinned -- so a pair reaching it came from a source that skipped that gate, and it throws."""
    pair = a_pair(
        subject_degrees=[1, 5, 3, 2, 1], subject_durations=[Fraction(1, 4)] * 5,
        subject_pitch_levels=[0, 4, 2, 1, 0],
        cs1_degrees=[3, 2, 1, 7, 1], cs1_durations=[Fraction(1, 4)] * 5,
        cs1_pitch_levels=[0, -1, -2, -3, -2],
        answer_type="tonal", home_key="C", metre=(4, 4))
    not_clean = dataclasses.replace(pair, answer_clean=False)
    try:
        resolve_material("counter_subject_with_answer", not_clean)
        raise AssertionError("expected the recipe to refuse a non-answer_clean pair")
    except AssertionError as exc:
        assert "answer_clean" in str(exc), exc


def check_answer_clean_gate_refuses_in_evaluate_pair() -> None:
    """evaluate_pair refuses a pair stamped not-answer_clean (the exposition's second entry
    would clash), and keeps the same pair when it is answer_clean."""
    from subject_generator.subject_dcp_brief import build_search_brief
    from subject_generator.subject_dcp_search import evaluate_pair
    e, s, x = Fraction(1, 8), Fraction(1, 16), Fraction(1, 4)
    pair = GeneratedSubjectPair(  # the certified seed-2 prize (subject_dcp_search_test)
        subject_degrees=[1, 4, 7, 6, 5, 6, 7, 1, 2],
        subject_durations=[x, e, e, e, e, s, s, s, s],
        answer_degrees=[5, 1, 4, 3, 2, 3, 4, 5, 6],
        answer_durations=[x, e, e, e, e, s, s, s, s], answer_type="real",
        cs1_degrees=[3, 2, 1, 7, 1, 2, 3, 2, 1],
        cs1_durations=[x, s, s, e, e, s, e, e, s],
        cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=[0, -4, -1, -2, -3, -2, -1, 0, 1],
        cs1_pitch_levels=[0, -1, -2, -3, -2, -1, 0, -1, -2], cs2_pitch_levels=None,
        zones=SubjectZones(kopfmotiv_end=3, fortspinnung_end=9, kadenz_end=9, codetta_end=None),
        home_key="C", metre=(4, 4), cs1_transform="counterpoint_solver",
        invertible_at=(8, 10, 12), inversion_shifts=((8, 14), (10, 16), (12, 11)))
    brief = build_search_brief(mode="major", seed=2, length_bars=1, metre=(4, 4),
                               harmonic_rhythm="bar")
    clean = evaluate_pair(pair=dataclasses.replace(pair, answer_clean=True), brief=brief, seed=2,
                          restrike_max=LIBRARY_LINE_RESTRIKE_MAX)
    dirty = evaluate_pair(pair=dataclasses.replace(pair, answer_clean=False), brief=brief, seed=2,
                          restrike_max=LIBRARY_LINE_RESTRIKE_MAX)
    assert clean is not None, "an answer_clean pair survives"
    assert dirty is None, "a non-answer_clean pair is refused at the second-entry gate"
