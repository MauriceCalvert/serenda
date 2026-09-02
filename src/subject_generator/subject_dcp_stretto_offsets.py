"""Stretto offset ENUMERATION and selection: the delays at which a subject
strettos viably, and the tightest one to use.

The enumeration/selection layer over ``subject_dcp_stretto``'s per-offset
consonance scorer (``evaluate_stretto_offset`` / ``OffsetResult``). Split from that
module (retirement Phase 2, M008 size) -- the scoring core and the offset walk are
read and changed independently. A real stretto is a TIGHT overlap: the follower
enters within the first half of the subject, so the two statements sound together
for at least half the span; a later entry is a near-sequential answer, not a stretto.
"""
from fractions import Fraction

from subject_generator.subject_dcp_stretto import OffsetResult, evaluate_stretto_offset


def _leader_onsets(durations: list[Fraction]) -> list[Fraction]:
    """The onset time of every note after the first (the candidate delays)."""
    onsets: list[Fraction] = []
    t: Fraction = Fraction(0)
    for dur in durations:
        t += dur
        onsets.append(t)
    return onsets[:-1]  # drop the final onset == total span (no overlap)


def viable_stretto_offsets(
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    answer_degrees: list[int],
    answer_durations: list[Fraction],
    metre: tuple[int, int],
    key: str,
    subject_alteration: list[int] | None = None,
) -> list[OffsetResult]:
    """Every note-onset delay at which the FULL subject strettos viably against
    BOTH its own delayed copy AND its tonal answer. Full subject, not just the
    head: a clash in the fortspinnung/kadenz tail is as real as one in the head.
    Only delays viable against both are returned (the subject-vs-subject result
    is reported, the answer stretto must also pass).

    *subject_alteration* (the solver's raised leading tone) SOUNDS on the leader in both
    verticals and on the SELF-stretto follower (a delayed copy is the same line, same leading
    tone). It is DROPPED on the ANSWER follower: the answer transposes every degree, and a
    raised leading tone moved to another degree is no longer a leading tone (the stretto
    counterpart of certify._derived_faults's tenth/twelfth rule)."""
    # A real stretto is a TIGHT overlap: the follower enters within the first
    # half of the subject, so the two statements sound together for at least half
    # the span. A later entry is a near-sequential answer, not a stretto.
    max_offset: Fraction = sum(subject_durations, Fraction(0)) / 2
    out: list[OffsetResult] = []
    for offset in _leader_onsets(durations=subject_durations):
        if offset > max_offset:
            break
        ss: OffsetResult = evaluate_stretto_offset(
            leader_degrees=subject_degrees, leader_durations=subject_durations,
            follower_degrees=subject_degrees, follower_durations=subject_durations,
            offset=offset, metre=metre, key=key,
            leader_alteration=subject_alteration, follower_alteration=subject_alteration,
        )
        if not ss.viable:
            continue
        sa: OffsetResult = evaluate_stretto_offset(
            leader_degrees=subject_degrees, leader_durations=subject_durations,
            follower_degrees=answer_degrees, follower_durations=answer_durations,
            offset=offset, metre=metre, key=key,
            leader_alteration=subject_alteration, follower_alteration=None,
        )
        if sa.viable:
            out.append(ss)
    return out


def viable_inversion_stretto_offsets(
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    inversion_degrees: list[int],
    metre: tuple[int, int],
    key: str,
    subject_alteration: list[int] | None = None,
) -> list[OffsetResult]:
    """Every note-onset delay at which the subject strettos viably against its own
    MELODIC INVERSION (contour reflected, same rhythm) -- the classic mirror
    stretto. The counterpart of viable_stretto_offsets for an inverted follower;
    andante's writers.py demoed exactly this (subject vs inversion). There is no
    answer to gate against here: the inversion is a transform of the subject, not a
    second entry, so only the subject-vs-inversion overlap is judged.

    The follower shares the subject's rhythm (inversion preserves durations), and
    the same half-span tightness rule applies -- a later entry is a mirror answer,
    not a stretto."""
    max_offset: Fraction = sum(subject_durations, Fraction(0)) / 2
    out: list[OffsetResult] = []
    for offset in _leader_onsets(durations=subject_durations):
        if offset > max_offset:
            break
        r: OffsetResult = evaluate_stretto_offset(
            leader_degrees=subject_degrees, leader_durations=subject_durations,
            follower_degrees=inversion_degrees, follower_durations=subject_durations,
            offset=offset, metre=metre, key=key,
            leader_alteration=subject_alteration, follower_alteration=None,
        )
        if r.viable:
            out.append(r)
    return out


def select_stretto_offset(
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    answer_degrees: list[int],
    answer_durations: list[Fraction],
    metre: tuple[int, int],
    key: str,
) -> Fraction | None:
    """The stretto delay the pair will use: the TIGHTEST viable offset (a stretto
    is prized for the closeness of its imitation; andante's live selection
    tie-breaks on the smallest offset). None when the subject strettos viably at
    no delay -- the entry planner then states it plainly rather than force a
    dissonant overlap. All returned offsets already clear the quality gate."""
    offsets: list[OffsetResult] = viable_stretto_offsets(
        subject_degrees=subject_degrees, subject_durations=subject_durations,
        answer_degrees=answer_degrees, answer_durations=answer_durations,
        metre=metre, key=key,
    )
    if not offsets:
        return None
    return min(offsets, key=lambda r: r.offset).offset
