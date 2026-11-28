"""The stretto certifier's per-point verdicts, and the accents neither voice strikes.

Split from `subject_dcp_stretto` (M008): `_check_verdict` and `_tally_points` judge the overlap's
check points -- the ATTACK onsets of either voice (`subject_checker_voices.find_common_offsets`) --
exactly as they did there. `held_accent_rejects` judges what those check points cannot see: a
STRONG beat inside the overlap that NEITHER voice strikes, where the vertical the ear hears is
the one both voices hold across it. The piece checker's R015 was blind the same way until W7
(2026-09-23), and the pair solver's law never was (it judges every strong cell); a stretto is the
third certificate over the same notes, so it asks the same question: a held strong-beat vertical
must be an invertible consonance or an admitted suspension, resolving before the next accent.
It is a REJECTION gate only -- a held strong point counts toward no quality -- so an offset with
no such point certifies exactly as before.
"""
from fractions import Fraction

from common.constants import PIECE_RUB_SEMITONE_CLASSES
from common.domain import IntervalPoint
from subject_generator.subject_checker_suspension import SuspensionVoice, admits_suspension
from subject_generator.subject_checker_voices import INVERTIBLE_CONSONANCE_ST, sounding_index
from theory.metre import is_strong_beat_onset
from theory.metre_beats import beat_onsets_in_range, next_strong_beat_onset

# Consonant on a WEAK beat (counted toward quality): the full set incl. P4/P5.
WEAK_CONSONANCE_ST: frozenset[int] = frozenset({0, 3, 4, 5, 7, 8, 9})
_TRITONE_ST: int = 6
# A perfect fourth or fifth on a STRONG beat: either voice may be the lower in a stretto, so the fifth is the less
# safe interval, but the specification asks only that thirds, sixths and octaves be favoured over a bare fifth.
# It is therefore COSTED (no consonant point, one unit of cost) and no longer rejects the offset.
_STRONG_COSTED_ST: frozenset[int] = frozenset({5, 7})
_SEMITONE_COST: int = 4

def _check_verdict(
    *, is_strong: bool, interval_st: int, suspended: bool,
) -> tuple[bool, int, int]:
    """Classify one overlap check-point by its interval class (semitones mod 12):
    ``(is_reject, consonant_delta, cost_delta)``. Flat guard clauses, not an
    if/elif dispatch (A001). A strong beat admits the invertible consonances and costs a
    perfect fourth or fifth; a weak beat rejects only the tritone and costs a passing dissonance.

    *suspended* is the caller's verdict that this strong-beat dissonance is a prepared
    suspension (`subject_checker_suspension.admits_suspension`, #0511). It does not make
    the vertical consonant -- it lets the figure be COSTED on the weak branch, the same
    treatment the same dissonance gets one beat later, instead of rejecting the offset."""
    if is_strong and interval_st in INVERTIBLE_CONSONANCE_ST:
        return False, 1, 0
    if is_strong and interval_st in _STRONG_COSTED_ST:
        return False, 0, 1
    if is_strong and not suspended:
        return True, 0, 0
    if interval_st == _TRITONE_ST:
        return True, 0, 0
    if interval_st in PIECE_RUB_SEMITONE_CLASSES:
        return False, 0, _SEMITONE_COST
    if interval_st in WEAK_CONSONANCE_ST:
        return False, 1, 0
    return False, 0, 1


def _tally_points(
    *, points: list[IntervalPoint], metre: tuple[int, int],
    leader: SuspensionVoice, follower: SuspensionVoice,
) -> tuple[bool, int, int]:
    """Walk the overlap's check points: ``(rejected, consonant_count, dissonance_cost)``.

    The suspension question is asked only where it can change the answer -- a strong beat
    whose class is not an invertible consonance, i.e. exactly the points the gate would
    otherwise reject the whole offset on."""
    consonant: int = 0
    cost: int = 0
    for p in points:
        interval_class: int = p.interval_st % 12
        strong: bool = is_strong_beat_onset(p.onset, metre)
        dissonant: bool = strong and interval_class not in INVERTIBLE_CONSONANCE_ST
        rejected, cons_delta, cost_delta = _check_verdict(
            is_strong=strong,
            interval_st=interval_class,
            suspended=dissonant and admits_suspension(
                leader=leader, follower=follower,
                onset=p.onset, interval_st=interval_class,
                resolve_by=next_strong_beat_onset(p.onset, metre)),
        )
        if rejected:
            return True, 0, 0
        consonant += cons_delta
        cost += cost_delta
    return False, consonant, cost


def held_accent_rejects(
    *, leader: SuspensionVoice, follower: SuspensionVoice, metre: tuple[int, int],
) -> bool:
    """True when a strong beat inside the overlap, struck by neither voice, sounds a vertical that
    is neither an invertible consonance nor an admitted suspension resolving before the next
    strong beat (module note). The lines are contiguous, so both cover every point of the
    overlap."""
    attacks: set[Fraction] = {e.onset for e in leader.events} | {e.onset for e in follower.events}
    start: Fraction = max(leader.events[0].onset, follower.events[0].onset)
    end: Fraction = min(leader.events[-1].end, follower.events[-1].end)
    for t in (beat_onsets_in_range(start=start, end=end, metre=metre) if start < end else []):
        if t in attacks or not is_strong_beat_onset(t, metre):
            continue
        interval: int = abs(leader.events[sounding_index(events=leader.events, onset=t)].midi
                            - follower.events[sounding_index(events=follower.events, onset=t)].midi
                            ) % 12  # lawcheck: L028 interval class
        if interval in INVERTIBLE_CONSONANCE_ST or interval in _STRONG_COSTED_ST or admits_suspension(
                leader=leader, follower=follower, onset=t, interval_st=interval,
                resolve_by=next_strong_beat_onset(t, metre)):
            continue
        return True
    return False
