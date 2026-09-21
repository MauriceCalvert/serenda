"""Voice-event construction, common-offset detection, interval sequence and
parallel-fault detection -- the low-level counterpoint primitives shared by the
treatment and cell-stretch checks. Two faults live here: the perfect-interval one
(semitone classes) and the DIATONIC lockstep run (#0509), which semitone classes
cannot express at all.

Moved out of subject_checker (M008 size split). `build_voice_events` since realises
each line on its OWN composed contour rather than re-deriving one inside a register
window (#0519); the rest is byte-identical to its original body.
"""
import logging
from fractions import Fraction

from common.domain import IntervalPoint, ParallelFault, VoiceEvent
from subject_generator.subject_checker_pitch import line_midi

_logger: logging.Logger = logging.getLogger(__name__)

CHECKER_LEAD_REGISTER: tuple[int, int] = (60, 74)
CHECKER_CS_REGISTER: tuple[int, int] = (43, 57)
PERFECT_INTERVALS_MOD12: frozenset[int] = frozenset({0, 7})
# LOCKSTEP: how many consecutive check points may hold ONE diatonic interval while both
# voices move before the passage is doubling rather than counterpoint. THREE (operator
# ruling 2026-09-21, #0509) -- the exact shape Bob refused, three tenths in a row: "the two
# lines move in lockstep ... it sounds like one melody that has grown thicker". Four was
# refused for missing that very piece; ranking it last instead of refusing was refused too,
# because a lockstep stretto would then still be drawn whenever a piece had nothing better.
LOCKSTEP_RUN_POINTS: int = 3


def build_voice_events(
    degrees: list[int],
    pitch_levels: list[int],
    durations: list[Fraction],
    onset_offset: Fraction,
    key: str,
    reference_reg: tuple[int, int],
    alterations: list[int] | None = None,
) -> list[VoiceEvent]:
    """Build the event sequence for one voice, on the line's OWN contour.

    *pitch_levels* is the composed diatonic contour (pl[0] = 0, relative to the head): the
    head seats in *reference_reg* and every later note follows the contour, so a step down
    is a step down wherever the line goes (#0519). It is REQUIRED -- a contour re-derived
    from the degrees alone is a different line, which is the defect this replaces.
    *alterations* (optional, per note) is a chromatic delta -- the solver's raised leading
    tone -- added to the realised MIDI so the stretto scorer judges what SOUNDS."""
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

    midis: list[int] = line_midi(
        degrees=degrees,
        pitch_levels=pitch_levels,
        key=key,
        register=reference_reg,
        alterations=alterations,
    )

    events: list[VoiceEvent] = []
    current_onset: Fraction = onset_offset
    for i in range(len(degrees)):
        events.append(VoiceEvent(
            onset=current_onset,
            end=current_onset + durations[i],
            degree=degrees[i],
            midi=midis[i],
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


def _sounding_index(
    events: list[VoiceEvent],
    onset: Fraction,
) -> int:
    """The index of the unique event covering *onset* (attacked there or sustaining)."""
    matches: list[int] = [
        i for i, ev in enumerate(events) if ev.onset <= onset < ev.end
    ]
    assert len(matches) == 1, (
        f"Expected exactly one event covering onset {onset}; "
        f"found {len(matches)}"
    )
    return matches[0]


def _find_sounding_event(
    events: list[VoiceEvent],
    onset: Fraction,
) -> VoiceEvent:
    """Find the unique event covering *onset*."""
    return events[_sounding_index(events=events, onset=onset)]


def checkpoint_positions(
    events: list[VoiceEvent],
    positions: list[int],
    common_offsets: list[Fraction],
) -> list[int]:
    """The DIATONIC position this voice sounds at each check point, attacked or sustained.

    *positions* is the line's per-note diatonic positions
    (`subject_checker_pitch.diatonic_positions`), which is the unit a semitone class cannot
    express: a chain of tenths alternates 15 and 16 semitones and reads as three different
    intervals, while its diatonic interval never moves (#0509)."""
    assert len(events) == len(positions), (
        f"events ({len(events)}) != positions ({len(positions)})"
    )
    return [
        positions[_sounding_index(events=events, onset=t)] for t in common_offsets
    ]


def has_diatonic_lockstep(
    points_a: list[int],
    points_b: list[int],
) -> bool:
    """LOCKSTEP_RUN_POINTS consecutive check points holding ONE diatonic interval while
    both voices MOVE -- doubling, not counterpoint (operator ruling 2026-09-21, #0509).

    The interval is measured between two lines seated in different registers, so it carries
    a constant anchor offset; only whether it CHANGES is read, and that offset cancels. Both
    voices moving is implied rather than tested twice: if the interval is unchanged the two
    voices moved by the same signed diatonic amount, so it suffices that one of them moved --
    an oblique pair (one holding) resets the run, which is what makes a suspension or a pedal
    innocent here."""
    assert len(points_a) == len(points_b), (
        f"check-point counts differ: {len(points_a)} vs {len(points_b)}"
    )
    run: int = 1
    for k in range(1, len(points_a)):
        held: bool = points_a[k] - points_b[k] == points_a[k - 1] - points_b[k - 1]
        run = run + 1 if held and points_a[k] != points_a[k - 1] else 1
        if run >= LOCKSTEP_RUN_POINTS:
            return True
    return False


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
