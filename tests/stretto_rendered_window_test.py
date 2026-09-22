"""The stretto certifier judges the window the piece SOUNDS (2026-09-22).

A delayed follower owes its whole statement, so it sounds `delay` past its leader's end, and the
leader carries on over that overhang with its companion line's tail (#0500). The certifier used
to judge only the overlap of the two statements, so it certified a window the piece does not
sound. The measured case is duetto G/1007 bar 23: library row `prize_C_74_04`, a mirror stretto
at 3/8, whose leader moves from the subject's last note into cs1's tail while the follower
makes the same move -- B3/B3 then D4/D4, parallel unisons, which blind Bob named.

The fixture below is that row's own lines (canonical key C), written out so the test does not
move when the library is re-swept.
"""
from fractions import Fraction

from common.testing.dto_builders import a_pair
from counterpoint.stretto_tail import (
    StatedLine,
    companion_line,
    join_steps,
    lead_line,
    subject_line,
)
from planner.entry_planner_lines import _line_for_voice
from subject_generator.subject_dcp_stretto import evaluate_stretto_offset
from subject_generator.subject_dcp_stretto_offsets import viable_inversion_stretto_offsets
from theory.harmony_degrees import melodic_inversion

_METRE: tuple[int, int] = (4, 4)
_KEY: str = "C"
_DELAY: Fraction = Fraction(3, 8)
_S16: Fraction = Fraction(1, 16)
_S8: Fraction = Fraction(1, 8)
_Q: Fraction = Fraction(1, 4)

# prize_C_74_04 (4-4_1bar_bar_2v): octave_frame(0, 2, 4, 7)+seq(x3)+arpeggio+hold(1/4)+close(1/4)
_SUBJECT = StatedLine(
    degrees=(5, 7, 2, 5, 5, 3, 3, 5),
    durations=(Fraction(3, 16), _S16, _S16, _S16, _Q, _S16, _S16, _Q),
    pitch_levels=(0, 2, 4, 7, 7, 5, 5, 7), alteration=None)
_CS1 = StatedLine(
    degrees=(3, 4, 5, 6, 7, 5, 6, 7),
    durations=(_S8, _S8, _Q, _S16, _S8, _S8, _S8, _S16),
    pitch_levels=(0, 1, 2, 3, 4, 2, 3, 4), alteration=None)


def _inversion() -> tuple[list[int], list[int]]:
    return melodic_inversion(degrees=list(_SUBJECT.degrees),
                             pitch_levels=list(_SUBJECT.pitch_levels),
                             opening_degree=_SUBJECT.degrees[0])


def check_join_steps_folds_every_residue_to_at_most_a_fourth() -> None:
    """The join is the one diatonic representative in -3..+3: a third up, a fourth either way,
    a unison -- never a fifth or wider, and never ambiguous."""
    assert join_steps(from_degree=5, to_degree=7) == 2
    assert join_steps(from_degree=5, to_degree=2) == -3
    assert join_steps(from_degree=1, to_degree=4) == 3
    assert join_steps(from_degree=1, to_degree=5) == -3
    assert join_steps(from_degree=3, to_degree=3) == 0
    assert all(-3 <= join_steps(from_degree=a, to_degree=b) <= 3
               for a in range(1, 8) for b in range(1, 8))


def check_the_tail_is_moved_into_the_subjects_frame() -> None:
    """cs1's levels count from cs1's OWN head (E in C), so appending them to the subject's
    put the tail in the wrong octaves -- the render sounded D4 B2 C4 D4 (in E minor) where the
    line is D4 B3 C4 D4. The tail keeps its contour (+0 -2 +1 +1) and joins the subject's last
    G a third up, on B."""
    lead = lead_line(subject=_SUBJECT, companion=_CS1, delay=_DELAY)
    assert lead.degrees[8:] == (7, 5, 6, 7), lead.degrees
    assert lead.pitch_levels[8:] == (9, 7, 8, 9), lead.pitch_levels
    assert sum(lead.durations, Fraction(0)) == sum(_SUBJECT.durations, Fraction(0)) + _DELAY


def check_the_planner_seats_the_same_line_the_certifier_judges() -> None:
    """One line, two readers (A007): the entry planner's octave assignment reads the lead
    line's contour, so its levels are `lead_line`'s, not the naive concatenation."""
    pair = a_pair(
        subject_degrees=list(_SUBJECT.degrees), subject_durations=list(_SUBJECT.durations),
        subject_pitch_levels=list(_SUBJECT.pitch_levels),
        cs1_degrees=list(_CS1.degrees), cs1_durations=list(_CS1.durations),
        cs1_pitch_levels=list(_CS1.pitch_levels))
    degrees, levels = _line_for_voice(
        treatment="mirror_stretto", pair=pair, voice_is_lead=True, delay=_DELAY)
    lead = lead_line(subject=subject_line(pair), companion=companion_line(pair), delay=_DELAY)
    assert (degrees, levels) == (list(lead.degrees), list(lead.pitch_levels))


def check_the_statement_window_alone_admitted_the_parallel() -> None:
    """The defect's own witness: judged on the two statements only, 3/8 is viable. This is
    what the library certified, and why the fixture below is a real rejection."""
    inv_degrees, inv_levels = _inversion()
    r = evaluate_stretto_offset(
        leader_degrees=list(_SUBJECT.degrees), leader_pitch_levels=list(_SUBJECT.pitch_levels),
        leader_durations=list(_SUBJECT.durations),
        follower_degrees=inv_degrees, follower_pitch_levels=inv_levels,
        follower_durations=list(_SUBJECT.durations),
        offset=_DELAY, metre=_METRE, key=_KEY)
    assert r.viable, r


def check_the_rendered_window_refuses_duetto_g1007s_mirror_stretto() -> None:
    """MUST REJECT: with the leader playing what the piece plays -- the subject, then cs1's
    tail -- the join sounds a perfect unison approached in similar motion against the
    inversion's own move, and 3/8 is not a mirror stretto this pair may deploy."""
    inv_degrees, inv_levels = _inversion()
    offsets = [r.offset for r in viable_inversion_stretto_offsets(
        subject_degrees=list(_SUBJECT.degrees), subject_pitch_levels=list(_SUBJECT.pitch_levels),
        subject_durations=list(_SUBJECT.durations),
        inversion_degrees=inv_degrees, inversion_pitch_levels=inv_levels,
        metre=_METRE, key=_KEY, companion=_CS1)]
    assert _DELAY not in offsets, offsets
