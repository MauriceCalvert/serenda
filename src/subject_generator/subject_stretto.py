"""Stretto consonance: per-offset counterpoint evaluation for the subject
generator, ported from andante/motifs (stretto_constraints + stretto_analyser).

The single home for "does this subject stretto, and how well". It replaces the
binary parallels-only test that was copied across the kopfmotiv gate, the
clean-offset count and the retired viability score. The criterion is
BEAT-STRENGTH-AWARE in semitone space (mod-7 cannot tell a struck tritone from a
plain fourth):

- STRONG beats take a hard INVERTIBLE-consonance gate -- unison/octave, thirds,
  sixths only (no fourth or fifth: in a stretto either voice may be the lower, so
  the fifth is not safe). A strong-beat dissonance rejects the offset.
- WEAK beats tolerate a costed passing dissonance: a tritone is fatal, a
  semitone/seventh is costed, everything else is fine.
- An offset is VIABLE only if quality = consonant/total >= STRETTO_MIN_QUALITY,
  the follower's first onset lands on a leader onset, and there is no parallel
  perfect. A subject's stretto RICHNESS is scored (count + tightness + quality)
  so the generator can prefer the most-strettoable subject.

Constants are andante's (shared/constants.py): quality floor 0.6, tritone 6,
semitone cost 4. serenda works in 1-based diatonic degrees + Fraction whole-note
durations; the vertical is realised to MIDI via the checker's reference registers
(interval class is register-invariant).
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain import VoiceEvent
from subject_generator.subject_checker import (
    CHECKER_CS_REGISTER,
    CHECKER_LEAD_REGISTER,
    build_voice_events,
    compute_interval_sequence,
    detect_parallel_faults,
    find_common_offsets,
)

# Semitone interval classes consonant on a STRONG beat: the INVERTIBLE
# consonances only -- unison/octave (0), minor/major third (3, 4), minor/major
# sixth (8, 9). The perfect fourth (5) and fifth (7) are excluded: a stretto does
# not fix which voice is lower, so the fifth inverts to a fourth and is unsafe.
INVERTIBLE_CONSONANCE_ST: frozenset[int] = frozenset({0, 3, 4, 8, 9})
# Consonant on a WEAK beat (counted toward quality): the full set incl. P4/P5.
WEAK_CONSONANCE_ST: frozenset[int] = frozenset({0, 3, 4, 5, 7, 8, 9})
_TRITONE_ST: int = 6
_SEMITONE_ST: frozenset[int] = frozenset({1, 11})  # m2 / M7
_SEMITONE_COST: int = 4
# Quality floor: below this fraction of consonant check-points the offset is not
# a viable stretto (andante STRETTO_MIN_QUALITY).
STRETTO_MIN_QUALITY: Fraction = Fraction(3, 5)
# A real stretto needs at least this many overlap check-points.
_MIN_OVERLAP_CHECKS: int = 3

# Strong-beat onsets within a bar, in whole-note units, per metre (andante
# _STRONG_BEAT_SLOTS): beat 1 always, plus beat 3 in 4/4 and the second
# dotted-crotchet group in 6/8.
_STRONG_BEATS: dict[tuple[int, int], frozenset[Fraction]] = {
    (4, 4): frozenset({Fraction(0), Fraction(1, 2)}),
    (3, 4): frozenset({Fraction(0)}),
    (2, 4): frozenset({Fraction(0)}),
    (6, 8): frozenset({Fraction(0), Fraction(3, 8)}),
    (3, 8): frozenset({Fraction(0)}),
    (2, 2): frozenset({Fraction(0), Fraction(1, 2)}),
}


@dataclass(frozen=True)
class OffsetResult:
    """Stretto viability at one delay for one subject (andante OffsetResult)."""
    offset: Fraction
    viable: bool
    consonant_count: int
    total_count: int
    dissonance_cost: int
    quality: Fraction


def _follower_onsets_aligned(
    events_leader: list[VoiceEvent],
    events_follower: list[VoiceEvent],
) -> bool:
    """andante's follower-onset alignment: the follower's FIRST onset in the
    overlap must coincide with a leader onset, and any later follower onset that
    does not must finish on or before the next leader onset (never straddle one).
    Rejects rhythmically impossible strettos."""
    leader_onsets: list[Fraction] = sorted({e.onset for e in events_leader})
    leader_onset_set: frozenset[Fraction] = frozenset(leader_onsets)
    leader_end: Fraction = events_leader[-1].end
    first: bool = True
    for ev in events_follower:
        if ev.onset >= leader_end:
            break
        if ev.onset in leader_onset_set:
            first = False
            continue
        if first:
            return False
        nxt: Fraction | None = next(
            (o for o in leader_onsets if o > ev.onset), None,
        )
        if nxt is None or ev.end > nxt:
            return False
    return True


def _is_strong(onset: Fraction, metre: tuple[int, int]) -> bool:
    bar_length: Fraction = Fraction(metre[0], metre[1])
    strong: frozenset[Fraction] = _STRONG_BEATS.get(
        metre, frozenset({Fraction(0)}),
    )
    return (onset % bar_length) in strong


def _check_verdict(*, is_strong: bool, interval_st: int) -> tuple[bool, int, int]:
    """Classify one overlap check-point by its interval class (semitones mod 12):
    ``(is_reject, consonant_delta, cost_delta)``. Flat guard clauses, not an
    if/elif dispatch (A001). A strong beat admits only the invertible consonances;
    a weak beat rejects only the tritone and costs a passing dissonance."""
    if is_strong and interval_st in INVERTIBLE_CONSONANCE_ST:
        return False, 1, 0
    if is_strong:
        return True, 0, 0
    if interval_st == _TRITONE_ST:
        return True, 0, 0
    if interval_st in _SEMITONE_ST:
        return False, 0, _SEMITONE_COST
    if interval_st in WEAK_CONSONANCE_ST:
        return False, 1, 0
    return False, 0, 1


def evaluate_stretto_offset(
    leader_degrees: list[int],
    leader_durations: list[Fraction],
    follower_degrees: list[int],
    follower_durations: list[Fraction],
    offset: Fraction,
    metre: tuple[int, int],
    key: str,
) -> OffsetResult:
    """Evaluate one stretto delay: leader vs the follower entering at *offset*.

    Beat-strength-aware (invertible consonances on strong beats, costed passing
    dissonance on weak beats), quality-gated at STRETTO_MIN_QUALITY, with the
    follower-onset alignment and a parallel-perfect guard."""
    reject: OffsetResult = OffsetResult(
        offset=offset, viable=False, consonant_count=0, total_count=0,
        dissonance_cost=0, quality=Fraction(0),
    )
    events_leader: list[VoiceEvent] = build_voice_events(
        degrees=list(leader_degrees), durations=list(leader_durations),
        onset_offset=Fraction(0), key=key, reference_reg=CHECKER_LEAD_REGISTER,
    )
    events_follower: list[VoiceEvent] = build_voice_events(
        degrees=list(follower_degrees), durations=list(follower_durations),
        onset_offset=offset, key=key, reference_reg=CHECKER_CS_REGISTER,
    )
    if not _follower_onsets_aligned(events_leader, events_follower):
        return reject
    common: list[Fraction] = find_common_offsets(
        events_a=events_leader, events_b=events_follower,
    )
    if len(common) < _MIN_OVERLAP_CHECKS:
        return reject
    points = compute_interval_sequence(
        events_a=events_leader, events_b=events_follower, common_offsets=common,
    )
    if detect_parallel_faults(
        points=points, treatment="stretto", key=key, stretto_offset=offset,
    ):
        return reject
    consonant: int = 0
    cost: int = 0
    for p in points:
        rejected, cons_delta, cost_delta = _check_verdict(
            is_strong=_is_strong(onset=p.onset, metre=metre),
            interval_st=p.interval_st % 12,
        )
        if rejected:
            return reject
        consonant += cons_delta
        cost += cost_delta
    total: int = len(points)
    quality: Fraction = Fraction(consonant, total)
    return OffsetResult(
        offset=offset, viable=quality >= STRETTO_MIN_QUALITY,
        consonant_count=consonant, total_count=total,
        dissonance_cost=cost, quality=quality,
    )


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
) -> list[OffsetResult]:
    """Every note-onset delay at which the FULL subject strettos viably against
    BOTH its own delayed copy AND its tonal answer. Full subject, not just the
    head: a clash in the fortspinnung/kadenz tail is as real as one in the head.
    Only delays viable against both are returned (the subject-vs-subject result
    is reported, the answer stretto must also pass)."""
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
        )
        if not ss.viable:
            continue
        sa: OffsetResult = evaluate_stretto_offset(
            leader_degrees=subject_degrees, leader_durations=subject_durations,
            follower_degrees=answer_degrees, follower_durations=answer_durations,
            offset=offset, metre=metre, key=key,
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
