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
  the follower's first onset lands on a leader onset, there is no parallel
  perfect, and the two lines never hold ONE DIATONIC interval through three
  consecutive check points while both move (#0509: that is doubling, and a
  semitone-class test cannot see it, because a chain of tenths alternates 15
  and 16 semitones). A subject's stretto RICHNESS is scored (count + tightness + quality)
  so the generator can prefer the most-strettoable subject.

Constants are andante's (shared/constants.py): quality floor 0.6, tritone 6,
semitone cost 4. serenda works in 1-based diatonic degrees + Fraction whole-note
durations; the vertical is realised to MIDI by SEATING each line's head in the
checker's reference register and following that line's own composed contour from
there (#0519). Every consonance set here is closed under ``c -> 12 - c``, so the
verdicts are invariant to which voice the seat puts on top; the CONTOUR is not
invariant, which is why the line is realised and not re-derived.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain import VoiceEvent
from theory.metre import is_strong_beat_onset
from subject_generator.subject_checker_pitch import diatonic_positions
from subject_generator.subject_checker_lockstep import (
    checkpoint_positions,
    has_diatonic_lockstep,
)
from subject_generator.subject_checker_voices import (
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
    Rejects rhythmically impossible strettos.

    THE TAIL (operator ruling 2026-09-21, #0522). A follower onset later than the
    leader's LAST onset used to be refused too, because the lookahead for "the next
    leader onset" returned nothing -- although no leader attack remains there to be
    straddled, so the rule stated above is vacuously satisfied. That branch was not
    the stated rule, and it was the single largest rejector in the certifier:
    measured over the committed frames it refused 60.9% of the 1-bar frame's
    candidate delays and 30.3% of the 2-bar frame's. It is a pure LENGTH artefact --
    the leader's final note is a larger share of a short subject -- and it refuses
    Bach: 14 of his 62 measured self-delays across the inventions and duetti die on
    it alone (`data/mined/*/stretto_alignment.yaml`).

    Nothing else is relaxed. The straddle rule stands, the half-span tightness bound
    is untouched (the follower still enters by the subject's midpoint), and the
    harmony in the leader's final note is judged exactly as before: `find_common_offsets`
    samples every attack of either voice, so a follower attack inside that note is a
    check point like any other."""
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
        if nxt is None:
            continue  # past the leader's last onset: no attack left to straddle
        if ev.end > nxt:
            return False
    return True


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
    leader_pitch_levels: list[int],
    leader_durations: list[Fraction],
    follower_degrees: list[int],
    follower_pitch_levels: list[int],
    follower_durations: list[Fraction],
    offset: Fraction,
    metre: tuple[int, int],
    key: str,
    leader_alteration: list[int] | None = None,
    follower_alteration: list[int] | None = None,
) -> OffsetResult:
    """Evaluate one stretto delay: leader vs the follower entering at *offset*.

    Beat-strength-aware (invertible consonances on strong beats, costed passing
    dissonance on weak beats), quality-gated at STRETTO_MIN_QUALITY, with the
    follower-onset alignment and a parallel-perfect guard. The optional alterations SOUND
    in the judged verticals; None on both is byte-identical. The caller chooses each voice's:
    the subject's own on a self-stretto follower, the answer's exact-transposition accidentals on
    an answer follower (viable_stretto_offsets), none on a melodic inversion
    (viable_inversion_stretto_offsets).

    Each voice carries its own composed CONTOUR (pl[0] = 0, its own head): the register is a
    seat for that head, not a window the line is folded into, so the direction a voice moves --
    which `detect_parallel_faults` reads and every melodic rule needs -- is the direction the
    composer wrote (#0519)."""
    reject: OffsetResult = OffsetResult(
        offset=offset, viable=False, consonant_count=0, total_count=0,
        dissonance_cost=0, quality=Fraction(0),
    )
    events_leader: list[VoiceEvent] = build_voice_events(
        degrees=list(leader_degrees), pitch_levels=list(leader_pitch_levels),
        durations=list(leader_durations),
        onset_offset=Fraction(0), key=key, reference_reg=CHECKER_LEAD_REGISTER,
        alterations=leader_alteration,
    )
    events_follower: list[VoiceEvent] = build_voice_events(
        degrees=list(follower_degrees), pitch_levels=list(follower_pitch_levels),
        durations=list(follower_durations),
        onset_offset=offset, key=key, reference_reg=CHECKER_CS_REGISTER,
        alterations=follower_alteration,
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
    if has_diatonic_lockstep(
        points_a=checkpoint_positions(
            events=events_leader, common_offsets=common,
            positions=diatonic_positions(
                degrees=list(leader_degrees), pitch_levels=list(leader_pitch_levels),
                key=key, register=CHECKER_LEAD_REGISTER)),
        points_b=checkpoint_positions(
            events=events_follower, common_offsets=common,
            positions=diatonic_positions(
                degrees=list(follower_degrees), pitch_levels=list(follower_pitch_levels),
                key=key, register=CHECKER_CS_REGISTER)),
    ):
        return reject
    consonant: int = 0
    cost: int = 0
    for p in points:
        rejected, cons_delta, cost_delta = _check_verdict(
            is_strong=is_strong_beat_onset(p.onset, metre),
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
