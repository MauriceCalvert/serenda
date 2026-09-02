"""Voice-event construction, common-offset detection, interval sequence and
parallel-fault detection -- the low-level counterpoint primitives shared by the
treatment and cell-stretch checks.

Verbatim move out of subject_checker (M008 size split): every def and constant
below is byte-identical to its original body.
"""
import logging
from fractions import Fraction

from common.domain import IntervalPoint, ParallelFault, VoiceEvent
from subject_generator.subject_checker_pitch import (
    _assign_octaves,
    _degree_and_octave_to_midi,
)

_logger: logging.Logger = logging.getLogger(__name__)

CHECKER_LEAD_REGISTER: tuple[int, int] = (60, 74)
CHECKER_CS_REGISTER: tuple[int, int] = (43, 57)
PERFECT_INTERVALS_MOD12: frozenset[int] = frozenset({0, 7})


def build_voice_events(
    degrees: list[int],
    durations: list[Fraction],
    onset_offset: Fraction,
    key: str,
    reference_reg: tuple[int, int],
    alterations: list[int] | None = None,
) -> list[VoiceEvent]:
    """Build the event sequence for one voice. *alterations* (optional, per note, aligned to
    *degrees*) is a chromatic delta -- the solver's raised leading tone -- added to the realised
    MIDI so the stretto scorer judges what SOUNDS. None is byte-identical to before."""
    assert len(degrees) == len(durations), (
        f"degrees length ({len(degrees)}) != durations length ({len(durations)})"
    )
    assert all(1 <= d <= 7 for d in degrees), (
        f"All degrees must be in [1, 7]; got {degrees}"
    )
    assert all(d > Fraction(0) for d in durations), (
        f"All durations must be > 0; got {durations}"
    )
    assert onset_offset >= Fraction(0), (
        f"onset_offset must be >= 0; got {onset_offset}"
    )

    octaves: list[int] = _assign_octaves(
        degrees=degrees,
        key=key,
        register=reference_reg,
    )

    events: list[VoiceEvent] = []
    current_onset: Fraction = onset_offset
    for i in range(len(degrees)):
        midi: int = _degree_and_octave_to_midi(
            degree=degrees[i],
            octave=octaves[i],
            key=key,
        )
        if alterations is not None:
            midi += alterations[i]
        events.append(VoiceEvent(
            onset=current_onset,
            end=current_onset + durations[i],
            degree=degrees[i],
            midi=midi,
        ))
        current_onset = current_onset + durations[i]
    return events


def find_common_offsets(
    events_a: list[VoiceEvent],
    events_b: list[VoiceEvent],
) -> list[Fraction]:
    """Return all time points where both voices are simultaneously sounding."""
    # Collect all attack onsets from both voices.
    candidates: set[Fraction] = set()
    for ev in events_a:
        candidates.add(ev.onset)
    for ev in events_b:
        candidates.add(ev.onset)

    result: list[Fraction] = []
    for t in sorted(candidates):
        a_sounding: bool = any(
            ev.onset <= t < ev.end for ev in events_a
        )
        b_sounding: bool = any(
            ev.onset <= t < ev.end for ev in events_b
        )
        if a_sounding and b_sounding:
            result.append(t)
    return result


def _find_sounding_event(
    events: list[VoiceEvent],
    onset: Fraction,
) -> VoiceEvent:
    """Find the unique event covering *onset*."""
    matches: list[VoiceEvent] = [
        ev for ev in events if ev.onset <= onset < ev.end
    ]
    assert len(matches) == 1, (
        f"Expected exactly one event covering onset {onset}; "
        f"found {len(matches)}"
    )
    return matches[0]


def compute_interval_sequence(
    events_a: list[VoiceEvent],
    events_b: list[VoiceEvent],
    common_offsets: list[Fraction],
) -> list[IntervalPoint]:
    """Compute interval and direction at each common offset."""
    points: list[IntervalPoint] = []
    prev_midi_a: int = 0
    prev_midi_b: int = 0

    for i, onset in enumerate(common_offsets):
        ev_a: VoiceEvent = _find_sounding_event(events=events_a, onset=onset)
        ev_b: VoiceEvent = _find_sounding_event(events=events_b, onset=onset)

        interval_st: int = abs(ev_a.midi - ev_b.midi)

        if i == 0:
            dir_a: int = 0
            dir_b: int = 0
        else:
            if ev_a.midi > prev_midi_a:
                dir_a = 1
            elif ev_a.midi < prev_midi_a:
                dir_a = -1
            else:
                dir_a = 0

            if ev_b.midi > prev_midi_b:
                dir_b = 1
            elif ev_b.midi < prev_midi_b:
                dir_b = -1
            else:
                dir_b = 0

        prev_midi_a = ev_a.midi
        prev_midi_b = ev_b.midi

        points.append(IntervalPoint(
            onset=onset,
            interval_st=interval_st,
            dir_a=dir_a,
            dir_b=dir_b,
        ))
    return points


def detect_parallel_faults(
    points: list[IntervalPoint],
    treatment: str,
    key: str,
    stretto_offset: Fraction | None,
) -> list[ParallelFault]:
    """Detect parallel perfect intervals in a sequence of IntervalPoints."""
    faults: list[ParallelFault] = []
    for i in range(1, len(points)):
        p_curr: IntervalPoint = points[i]
        p_prev: IntervalPoint = points[i - 1]

        if (p_curr.interval_st % 12 in PERFECT_INTERVALS_MOD12
                and p_curr.dir_a == p_curr.dir_b
                and p_curr.dir_a != 0):
            faults.append(ParallelFault(
                onset_from=p_prev.onset,
                onset_to=p_curr.onset,
                interval_st=p_curr.interval_st,
                treatment=treatment,
                key=key,
                stretto_offset=stretto_offset,
            ))
    return faults


def pair_has_parallel_fault(
    leader_degrees: list[int],
    leader_durations: list[Fraction],
    follower_degrees: list[int],
    follower_durations: list[Fraction],
    follower_offset: Fraction,
    key: str,
    treatment: str,
    stretto_offset: Fraction | None,
) -> bool:
    """True iff the leader (lead register) over the follower (cs register) carries a
    parallel perfect fault.

    The single shared "build two voices -> common offsets -> parallel detect" probe
    (finding 0171, A007): the scorer's stretto/sequence checks
    (subject_scorer_stretto, subject_scorer_harmony) and the objective transform
    counts (objective_transform_counts._is_clean_pair) both route through this one
    definition of a clean overlap. The follower enters at *follower_offset*;
    *stretto_offset* is the treatment tag handed to detect_parallel_faults, kept
    distinct from the onset so a sequence check offsets at 0 yet tags None."""
    events_leader: list[VoiceEvent] = build_voice_events(
        degrees=leader_degrees, durations=leader_durations,
        onset_offset=Fraction(0), key=key, reference_reg=CHECKER_LEAD_REGISTER,
    )
    events_follower: list[VoiceEvent] = build_voice_events(
        degrees=follower_degrees, durations=follower_durations,
        onset_offset=follower_offset, key=key, reference_reg=CHECKER_CS_REGISTER,
    )
    common: list[Fraction] = find_common_offsets(
        events_a=events_leader, events_b=events_follower,
    )
    if not common:
        return False
    points: list[IntervalPoint] = compute_interval_sequence(
        events_a=events_leader, events_b=events_follower, common_offsets=common,
    )
    return bool(detect_parallel_faults(
        points=points, treatment=treatment, key=key, stretto_offset=stretto_offset,
    ))
