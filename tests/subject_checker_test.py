from fractions import Fraction

from common.domain import IntervalPoint, VoiceEvent
from subject_generator.subject_checker_voices import (
    CHECKER_LEAD_REGISTER,
    build_voice_events,
    compute_interval_sequence,
    detect_parallel_faults,
    find_common_offsets,
)


# ---------------------------------------------------------------------------
# build_voice_events
# ---------------------------------------------------------------------------

def check_build_voice_events_basic() -> None:
    """Build events for [5, 4, 3] in C, CHECKER_LEAD_REGISTER."""
    events = build_voice_events(
        degrees=[5, 4, 3],
        durations=[Fraction(1, 4), Fraction(1, 4), Fraction(1, 4)],
        onset_offset=Fraction(0),
        key="C",
        reference_reg=CHECKER_LEAD_REGISTER,
    )
    assert len(events) == 3
    assert events[0].onset == Fraction(0)
    assert events[1].onset == Fraction(1, 4)
    assert events[2].onset == Fraction(1, 2)
    # G4=67, F4=65, E4=64 (centre of (60,74) is 67)
    assert events[0].midi == 67, f"Expected G4=67, got {events[0].midi}"
    assert events[1].midi == 65, f"Expected F4=65, got {events[1].midi}"
    assert events[2].midi == 64, f"Expected E4=64, got {events[2].midi}"


def check_build_voice_events_onset_offset() -> None:
    """First event onset should equal onset_offset."""
    events = build_voice_events(
        degrees=[1],
        durations=[Fraction(1, 4)],
        onset_offset=Fraction(1),
        key="C",
        reference_reg=CHECKER_LEAD_REGISTER,
    )
    assert events[0].onset == Fraction(1)


# ---------------------------------------------------------------------------
# find_common_offsets
# ---------------------------------------------------------------------------

def check_common_offsets_simultaneous() -> None:
    """Two simultaneous notes share onset 0."""
    a = [VoiceEvent(onset=Fraction(0), end=Fraction(1), degree=1, midi=60)]
    b = [VoiceEvent(onset=Fraction(0), end=Fraction(1), degree=5, midi=55)]
    result = find_common_offsets(events_a=a, events_b=b)
    assert result == [Fraction(0)]


def check_common_offsets_sustain_overlap() -> None:
    """Voice A sustains [0,1), Voice B attacks at 1/4 -- common offset at 1/4."""
    a = [VoiceEvent(onset=Fraction(0), end=Fraction(1), degree=1, midi=60)]
    b = [VoiceEvent(onset=Fraction(1, 4), end=Fraction(1), degree=5, midi=55)]
    result = find_common_offsets(events_a=a, events_b=b)
    assert Fraction(1, 4) in result
    assert Fraction(0) not in result


def check_common_offsets_no_overlap() -> None:
    """Voice A [0,1/4), Voice B [1/4,1/2) -- no overlap."""
    a = [VoiceEvent(onset=Fraction(0), end=Fraction(1, 4), degree=1, midi=60)]
    b = [VoiceEvent(onset=Fraction(1, 4), end=Fraction(1, 2), degree=5, midi=55)]
    result = find_common_offsets(events_a=a, events_b=b)
    assert result == []


# ---------------------------------------------------------------------------
# compute_interval_sequence
# ---------------------------------------------------------------------------

def check_compute_interval_octave() -> None:
    """MIDI 67 and 55 -> interval 12 (octave)."""
    a = [VoiceEvent(onset=Fraction(0), end=Fraction(1), degree=5, midi=67)]
    b = [VoiceEvent(onset=Fraction(0), end=Fraction(1), degree=5, midi=55)]
    points = compute_interval_sequence(
        events_a=a,
        events_b=b,
        common_offsets=[Fraction(0)],
    )
    assert points[0].interval_st == 12
    assert points[0].interval_st % 12 == 0


def check_compute_interval_fifth() -> None:
    """MIDI 67 and 60 -> interval 7 (fifth)."""
    a = [VoiceEvent(onset=Fraction(0), end=Fraction(1), degree=5, midi=67)]
    b = [VoiceEvent(onset=Fraction(0), end=Fraction(1), degree=1, midi=60)]
    points = compute_interval_sequence(
        events_a=a,
        events_b=b,
        common_offsets=[Fraction(0)],
    )
    assert points[0].interval_st == 7
    assert points[0].interval_st % 12 == 7


# ---------------------------------------------------------------------------
# detect_parallel_faults
# ---------------------------------------------------------------------------

def check_detect_parallel_octaves() -> None:
    """Two points with octave interval and same direction -> fault."""
    points = [
        IntervalPoint(onset=Fraction(0), interval_st=12, dir_a=0, dir_b=0),
        IntervalPoint(onset=Fraction(1, 4), interval_st=12, dir_a=1, dir_b=1),
    ]
    faults = detect_parallel_faults(
        points=points,
        treatment="statement",
        key="C",
        stretto_offset=None,
    )
    assert len(faults) == 1
    assert faults[0].interval_st == 12


def check_detect_parallel_fifths() -> None:
    """Two points with fifth interval and same direction -> fault."""
    points = [
        IntervalPoint(onset=Fraction(0), interval_st=7, dir_a=0, dir_b=0),
        IntervalPoint(onset=Fraction(1, 4), interval_st=7, dir_a=-1, dir_b=-1),
    ]
    faults = detect_parallel_faults(
        points=points,
        treatment="statement",
        key="C",
        stretto_offset=None,
    )
    assert len(faults) == 1
    assert faults[0].interval_st == 7


def check_detect_no_fault_contrary() -> None:
    """Octave with contrary motion -> no fault."""
    points = [
        IntervalPoint(onset=Fraction(0), interval_st=12, dir_a=0, dir_b=0),
        IntervalPoint(onset=Fraction(1, 4), interval_st=12, dir_a=1, dir_b=-1),
    ]
    faults = detect_parallel_faults(
        points=points,
        treatment="statement",
        key="C",
        stretto_offset=None,
    )
    assert len(faults) == 0


def check_detect_no_fault_fourth() -> None:
    """Compound fourth (17 % 12 = 5, not in {0,7}) -> no fault."""
    points = [
        IntervalPoint(onset=Fraction(0), interval_st=17, dir_a=0, dir_b=0),
        IntervalPoint(onset=Fraction(1, 4), interval_st=17, dir_a=1, dir_b=1),
    ]
    faults = detect_parallel_faults(
        points=points,
        treatment="statement",
        key="C",
        stretto_offset=None,
    )
    assert len(faults) == 0


def check_detect_no_fault_diminished_fifth() -> None:
    """Diminished fifth (6 % 12 = 6, not in {0,7}) -> no fault."""
    points = [
        IntervalPoint(onset=Fraction(0), interval_st=6, dir_a=0, dir_b=0),
        IntervalPoint(onset=Fraction(1, 4), interval_st=6, dir_a=1, dir_b=1),
    ]
    faults = detect_parallel_faults(
        points=points,
        treatment="statement",
        key="C",
        stretto_offset=None,
    )
    assert len(faults) == 0
