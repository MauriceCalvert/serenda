"""Stretto offset ENUMERATION and selection: the delays at which a subject
strettos viably, and the tightest one to use.

The enumeration/selection layer over ``subject_dcp_stretto``'s per-offset
consonance scorer (``evaluate_stretto_offset`` / ``OffsetResult``). Split from that
module (retirement Phase 2, M008 size) -- the scoring core and the offset walk are
read and changed independently. A real stretto is a TIGHT overlap: the follower
enters within the first half of the subject, so the two statements sound together
for at least half the span; a later entry is a near-sequential answer, not a stretto.

**The judged window is the whole time the follower sounds (2026-09-22).** A delayed follower
still owes its whole statement, so it sounds for `delay` past its leader's end, and over that
overhang the leader carries on with its companion line's tail (#0500). In the two passes the
entry renderer PLAYS -- the self-stretto and the mirror stretto -- the leader judged here is
therefore `counterpoint.stretto_tail.lead_line`, the exact line the renderer emits, and not the
bare subject. Judging only the overlap of the two statements certified a window the piece does
not sound: duetto G/1007's mirror stretto at 3/8 was admitted although its join into the tail
sounds parallel unisons (B3/B3 -> D4/D4). The answer pass, which no treatment renders, keeps
the bare statements (see `viable_stretto_offsets`).
"""
from fractions import Fraction

from counterpoint.stretto_truncate import truncated
from counterpoint.stretto_tail import StatedLine, lead_line
from subject_generator.subject_dcp_stretto import OffsetResult, evaluate_stretto_offset


def _leader_onsets(durations: list[Fraction]) -> list[Fraction]:
    """The onset time of every note after the first (the candidate delays)."""
    onsets: list[Fraction] = []
    t: Fraction = Fraction(0)
    for dur in durations:
        t += dur
        onsets.append(t)
    return onsets[:-1]  # drop the final onset == total span (no overlap)


def _leader(subject: StatedLine, companion: StatedLine | None, delay: Fraction) -> StatedLine:
    """The leader's whole line: the subject and cs1's tail, or a swept subject's bare statement (no companion)."""
    return subject if companion is None else lead_line(subject=subject, companion=companion, delay=delay)


def _judge(
    *, lead: StatedLine, span: Fraction, follower_degrees: list[int],
    follower_pitch_levels: list[int], follower_durations: list[Fraction],
    follower_alteration: list[int] | None, offset: Fraction, metre: tuple[int, int], key: str,
    truncate: bool = False,
) -> OffsetResult:
    """One delay, the leader playing its whole line (statement + companion tail). With *truncate* (a swept
    subject) the follower stops where the leader's statement ends, so the window judged is the overlap alone."""
    if truncate:
        cut = truncated(StatedLine(degrees=tuple(follower_degrees), durations=tuple(follower_durations),
                                   pitch_levels=tuple(follower_pitch_levels),
                                   alteration=None if follower_alteration is None else tuple(follower_alteration)),
                        span - offset)
        follower_degrees, follower_durations, follower_pitch_levels = (
            list(cut.degrees), list(cut.durations), list(cut.pitch_levels))
        follower_alteration = None if cut.alteration is None else list(cut.alteration)
    return evaluate_stretto_offset(
        leader_degrees=list(lead.degrees), leader_pitch_levels=list(lead.pitch_levels),
        leader_durations=list(lead.durations),
        follower_degrees=follower_degrees, follower_pitch_levels=follower_pitch_levels,
        follower_durations=follower_durations,
        offset=offset, metre=metre, key=key,
        leader_alteration=None if lead.alteration is None else list(lead.alteration),
        follower_alteration=follower_alteration,
        leader_statement_span=span,
    )


def viable_stretto_offsets(
    subject_degrees: list[int],
    subject_pitch_levels: list[int],
    subject_durations: list[Fraction],
    answer_degrees: list[int],
    answer_pitch_levels: list[int],
    answer_durations: list[Fraction],
    metre: tuple[int, int],
    key: str,
    companion: StatedLine | None,
    subject_alteration: list[int] | None = None,
    answer_alteration: list[int] | None = None,
) -> list[OffsetResult]:
    """Every note-onset delay at which the FULL subject strettos viably against
    BOTH its own delayed copy AND its tonal answer. Full subject, not just the
    head: a clash in the fortspinnung/kadenz tail is as real as one in the head.
    Only delays viable against both are returned (the subject-vs-subject result
    is reported, the answer stretto must also pass).

    *companion* is the pair's cs1, whose tail the leader plays over the follower's overhang
    (module docstring); None for a swept subject, whose stretto is the overlap alone: the leader is the
    bare statement and the follower is truncated where it ends (`counterpoint.stretto_truncate`). Either way
    the judged line is the line that sounds (L031).

    *subject_alteration* (the solver's raised leading tone) SOUNDS on the leader in both
    verticals and on the SELF-stretto follower (a delayed copy is the same line, same leading
    tone). The subject's own alteration is not carried to the ANSWER follower, which takes its own.

    The ANSWER follower sounds *answer_alteration*, the answer's own accidentals: it is an exact
    transposition (#0436, counterpoint.answer_transposition), so its raised notes are the dominant's
    (F# for B in C), the same answer the exposition sounds and the answer-clean gate judges."""
    # A real stretto is a TIGHT overlap: the follower enters within the first
    # half of the subject, so the two statements sound together for at least half
    # the span. A later entry is a near-sequential answer, not a stretto.
    span: Fraction = sum(subject_durations, Fraction(0))
    max_offset: Fraction = span / 2
    subject: StatedLine = StatedLine(
        degrees=tuple(subject_degrees), durations=tuple(subject_durations),
        pitch_levels=tuple(subject_pitch_levels),
        alteration=None if subject_alteration is None else tuple(subject_alteration))
    out: list[OffsetResult] = []
    for offset in _leader_onsets(durations=subject_durations):
        if offset > max_offset:
            break
        lead: StatedLine = _leader(subject, companion, offset)
        ss: OffsetResult = _judge(
            lead=lead, span=span, follower_degrees=subject_degrees,
            follower_pitch_levels=subject_pitch_levels, follower_durations=subject_durations,
            follower_alteration=subject_alteration, offset=offset, metre=metre, key=key,
            truncate=companion is None)
        if not ss.viable:
            continue
        # The ANSWER pass keeps the bare statements. No entry treatment renders an answer
        # FOLLOWER at a delay (a stretto's follower is the subject, a mirror's its inversion), so
        # there is no rendered overhang to judge; and against an answer the leader's certified
        # companion would be the TRANSPORTED cs1 (the exposition's second entry), not the raw
        # tail `lead_line` builds. The pass stays the capability test it has always been.
        sa: OffsetResult = evaluate_stretto_offset(
            leader_degrees=subject_degrees, leader_pitch_levels=subject_pitch_levels,
            leader_durations=subject_durations,
            follower_degrees=answer_degrees, follower_pitch_levels=answer_pitch_levels,
            follower_durations=answer_durations,
            offset=offset, metre=metre, key=key,
            leader_alteration=subject_alteration, follower_alteration=answer_alteration,
        )
        if sa.viable:
            out.append(ss)
    return out


def viable_inversion_stretto_offsets(
    subject_degrees: list[int],
    subject_pitch_levels: list[int],
    subject_durations: list[Fraction],
    inversion_degrees: list[int],
    inversion_pitch_levels: list[int],
    metre: tuple[int, int],
    key: str,
    companion: StatedLine | None,
    subject_alteration: list[int] | None = None,
) -> list[OffsetResult]:
    """Every note-onset delay at which the subject strettos viably against its own
    MELODIC INVERSION (contour reflected, same rhythm) -- the classic mirror
    stretto. The counterpart of viable_stretto_offsets for an inverted follower;
    andante's writers.py demoed exactly this (subject vs inversion). There is no
    answer to gate against here: the inversion is a transform of the subject, not a
    second entry, so only the subject-vs-inversion overlap is judged.

    *companion* (cs1, required) is judged over the overhang against the INVERSION's tail -- a
    vertical the pair never certified, because cs1 was solved against the subject.

    The follower shares the subject's rhythm (inversion preserves durations), and
    the same half-span tightness rule applies -- a later entry is a mirror answer,
    not a stretto."""
    span: Fraction = sum(subject_durations, Fraction(0))
    max_offset: Fraction = span / 2
    subject: StatedLine = StatedLine(
        degrees=tuple(subject_degrees), durations=tuple(subject_durations),
        pitch_levels=tuple(subject_pitch_levels),
        alteration=None if subject_alteration is None else tuple(subject_alteration))
    out: list[OffsetResult] = []
    for offset in _leader_onsets(durations=subject_durations):
        if offset > max_offset:
            break
        r: OffsetResult = _judge(
            lead=_leader(subject, companion, offset), span=span,
            follower_degrees=inversion_degrees, follower_pitch_levels=inversion_pitch_levels,
            follower_durations=subject_durations, follower_alteration=None,
            offset=offset, metre=metre, key=key, truncate=companion is None)
        if r.viable:
            out.append(r)
    return out
