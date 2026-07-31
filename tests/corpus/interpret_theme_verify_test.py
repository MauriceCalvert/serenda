"""Falsifiable tests for the T5 verify tail -- ritornello / episode / countersubject (E007).

Each detector ships with the fixture it must REJECT, and the rejects are the point: all three
roles are structural claims layered on an interval match, so a detector that never refuses would
label every post-cadential entry a return, every rest an episode and every accompaniment a
countersubject. Finding 0190 names two of these rejects by hand (a head stated once is no
ritornello; wall-to-wall entries leave no episode) and both are below.
"""
from __future__ import annotations

from corpus.tools.canonical.interpret_theme import Match
from corpus.tools.canonical.interpret_theme_verify import (RETURN_WINDOW, countersubject,
                                                           episodes, returns)

# One lead line of ten notes at unit offsets. Its intervals repeat 1,2,3 so a window can be
# matched elsewhere without the whole line matching.
_LEAD = (1, [1, 2, 3, 1, 2, 3, 1, 2, 3, None], [float(i) for i in range(10)], [0] * 10)
_ANSWER = Match(2, 2.0, 6.0, "exact")


def _follower(intervals: list[int | None]) -> tuple:
    return (2, intervals, [float(i) for i in range(10)], [0] * 10)


def check_an_exact_entry_at_the_seam_is_a_return() -> None:
    entries = [Match(2, 4.0, 8.0, "exact")]
    assert returns(entries, [4.0]) == frozenset({0})


def check_a_late_entry_is_not_a_return() -> None:
    """REJECT: an entry past the seam window is simply the next entry. Without this bound every
    subject statement following any interior cadence would be labelled a ritornello."""
    entries = [Match(2, 4.0 + RETURN_WINDOW + 0.5, 9.0, "exact")]
    assert returns(entries, [4.0]) == frozenset()


def check_a_contour_entry_is_not_a_return() -> None:
    """REJECT: a ritornello returns NEAR-VERBATIM. A sign-only match at the seam is not it."""
    assert returns([Match(2, 4.0, 8.0, "contour")], [4.0]) == frozenset()


def check_one_return_per_seam() -> None:
    """A stretto pair after one cadence is one return, not two -- the earliest entry takes it."""
    entries = [Match(2, 4.0, 8.0, "exact"), Match(3, 4.5, 8.5, "exact")]
    assert returns(entries, [4.0]) == frozenset({0})


def check_a_head_stated_once_has_no_return() -> None:
    """REJECT (finding 0190's named fixture): no entries, so no cadence can produce a return."""
    assert returns([], [4.0, 9.0]) == frozenset()


def check_an_uncadenced_gap_is_an_episode() -> None:
    out = episodes([(0.0, 2.0), (10.0, 12.0)], [], 12.0, 2.0)
    assert [(s.role, s.off_lo, s.off_hi, s.actuator) for s in out] == [
        ("episode", 2.0, 10.0, None)]


def check_wall_to_wall_entries_leave_no_episode() -> None:
    """REJECT (finding 0190's named fixture): entries touching end to end. An episode is the
    subject's ABSENCE, so a texture that never stops stating it has none."""
    assert episodes([(0.0, 2.0), (2.0, 4.0), (4.0, 6.0)], [], 6.0, 2.0) == []


def check_a_cadence_divides_a_gap_rather_than_filling_it() -> None:
    """REJECT: a gap a cadence cuts is a structural division, a different fact from the subject
    being absent -- so it is not reported as one long episode."""
    assert episodes([(0.0, 2.0), (10.0, 12.0)], [5.0], 12.0, 2.0) == []


def check_a_gap_shorter_than_the_head_is_not_an_episode() -> None:
    """REJECT: the yardstick is the head's own length, so a one-beat breath never qualifies."""
    assert episodes([(0.0, 2.0), (3.0, 5.0)], [], 5.0, 2.0) == []


def check_countersubject_needs_a_recurrence() -> None:
    """The lead's figure against the answer is [3, 1, 2]; it returns in the other stream against
    a later entry, so it is a countersubject and both places are marked."""
    later = Match(1, 6.0, 10.0, "exact")
    follower = _follower([0, 0, 0, 0, 0, 0, 3, 1, 2, None])
    out = countersubject(lead=_LEAD, answer=_ANSWER, entries=[_ANSWER, later],
                         streams=[_LEAD, follower])
    assert [(s.actuator, s.off_lo, s.off_hi, s.role) for s in out] == [
        (1, 2.0, 6.0, "countersubject"), (2, 6.0, 10.0, "countersubject")]


def check_material_that_never_returns_is_not_a_countersubject() -> None:
    """REJECT: material merely concurrent with the answer is whatever the lead was playing.
    Only the recurrence makes it a countersubject, and this follower states something else."""
    later = Match(1, 6.0, 10.0, "exact")
    follower = _follower([0, 0, 0, 0, 0, 0, -5, -4, -3, None])
    assert countersubject(lead=_LEAD, answer=_ANSWER, entries=[_ANSWER, later],
                          streams=[_LEAD, follower]) == []


def check_a_figure_too_short_to_discriminate_is_refused() -> None:
    """REJECT: a two-interval scrap matches by accident. The answer here spans three notes, so
    the lead's window yields two intervals and the label is withheld."""
    short = Match(2, 2.0, 5.0, "exact")
    follower = _follower([0, 0, 0, 0, 0, 3, 1, 2, 3, None])
    assert countersubject(lead=_LEAD, answer=short, entries=[short, Match(1, 6.0, 10.0, "exact")],
                          streams=[_LEAD, follower]) == []


def check_a_doubtful_window_yields_no_countersubject() -> None:
    """REJECT: a window carrying a doubtful interval is not a melodic figure, so it cannot be
    the material a countersubject is identified by -- the same gate `interpret_theme` applies."""
    doubtful = (1, [1, 2, 3, 1, 2, 3, 1, 2, 3, None], [float(i) for i in range(10)],
                [0, 0, 0, 1, 0, 0, 0, 0, 0, 0])
    later = Match(1, 6.0, 10.0, "exact")
    follower = _follower([0, 0, 0, 0, 0, 0, 3, 1, 2, None])
    assert countersubject(lead=doubtful, answer=_ANSWER, entries=[_ANSWER, later],
                          streams=[doubtful, follower]) == []
