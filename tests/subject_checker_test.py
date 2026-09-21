from fractions import Fraction

from common.domain import IntervalPoint, VoiceEvent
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


# ---------------------------------------------------------------------------
# build_voice_events
# ---------------------------------------------------------------------------

def check_build_voice_events_basic() -> None:
    """Build events for [5, 4, 3] in C, CHECKER_LEAD_REGISTER."""
    events = build_voice_events(
        degrees=[5, 4, 3],
        pitch_levels=[0, -1, -2],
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
        pitch_levels=[0],
        durations=[Fraction(1, 4)],
        onset_offset=Fraction(1),
        key="C",
        reference_reg=CHECKER_LEAD_REGISTER,
    )
    assert events[0].onset == Fraction(1)


def check_build_voice_events_follows_the_composed_contour() -> None:
    """#0519's own repro: a plain descending scale must come out descending.

    `subject_Am_57_39` of the committed `4-4_1bar_bar_2v` frame -- degrees
    [5,4,3,2,...] over levels [0,-1,-2,-3,...], every step down by one diatonic
    step. The old window-fitting realiser flipped the octave when the line left
    the leader register's 14-semitone window, so its third and fourth notes came
    out 60 then 71: a leap UP of eleven semitones where the composer wrote a step
    down. Nothing that reads direction could survive that."""
    degrees = [5, 4, 3, 2, 4, 3, 2, 1, 1, 1]
    levels = [0, -1, -2, -3, -1, -2, -3, -4, 3, 3]
    events = build_voice_events(
        degrees=degrees,
        pitch_levels=levels,
        durations=[Fraction(1, 8)] * 10,
        onset_offset=Fraction(0),
        key="Am",
        reference_reg=CHECKER_LEAD_REGISTER,
    )
    midis = [e.midi for e in events]
    assert midis[:4] == [64, 62, 60, 59], midis
    assert all(b < a for a, b in zip(midis[:4], midis[1:4])), (
        f"the composer's descending scale must descend; got {midis[:4]}"
    )


def check_build_voice_events_rejects_a_contour_that_is_not_the_degrees() -> None:
    """MUST REJECT: degrees and pitch levels that describe different lines.

    Level 2 above an opening degree 1 is degree 3, never degree 2. A realiser that
    took one and ignored the other would silently sound a line nobody wrote."""
    try:
        build_voice_events(
            degrees=[1, 2],
            pitch_levels=[0, 2],
            durations=[Fraction(1, 4)] * 2,
            onset_offset=Fraction(0),
            key="C",
            reference_reg=CHECKER_LEAD_REGISTER,
        )
    except AssertionError:
        return
    assert False, "an inconsistent (degree, pitch_level) pair must be refused"


def check_build_voice_events_rejects_unanchored_pitch_levels() -> None:
    """MUST REJECT: a contour not relative to its own head (pl[0] != 0).

    The seat is the HEAD's; levels anchored elsewhere would seat the whole line
    wrong, silently, which is how an answer's levels would arrive if a caller
    forgot to normalise them."""
    try:
        build_voice_events(
            degrees=[1, 2],
            pitch_levels=[3, 4],
            durations=[Fraction(1, 4)] * 2,
            onset_offset=Fraction(0),
            key="C",
            reference_reg=CHECKER_LEAD_REGISTER,
        )
    except AssertionError:
        return
    assert False, "pitch levels not anchored on the head must be refused"


def check_diatonic_positions_track_the_realised_line() -> None:
    """The diatonic reading and the MIDI reading are one line -- and they are not
    interchangeable. Two lines rising in parallel tenths hold ONE diatonic interval
    and sound THREE semitone distances (27, 27, 28, classes 3, 3, 4), which is why
    a semitone-class test cannot see a parallel chain (#0509)."""
    hi_deg, lo_deg, levels = [1, 2, 3], [6, 7, 1], [0, 1, 2]
    lead = build_voice_events(
        degrees=hi_deg, pitch_levels=levels, durations=[Fraction(1, 4)] * 3,
        onset_offset=Fraction(0), key="C", reference_reg=CHECKER_LEAD_REGISTER)
    low = build_voice_events(
        degrees=lo_deg, pitch_levels=levels, durations=[Fraction(1, 4)] * 3,
        onset_offset=Fraction(0), key="C", reference_reg=CHECKER_CS_REGISTER)
    pos_hi = diatonic_positions(
        degrees=hi_deg, pitch_levels=levels, key="C", register=CHECKER_LEAD_REGISTER)
    pos_lo = diatonic_positions(
        degrees=lo_deg, pitch_levels=levels, key="C", register=CHECKER_CS_REGISTER)
    assert [h - l for h, l in zip(pos_hi, pos_lo)] == [16, 16, 16], (pos_hi, pos_lo)
    semitones = [h.midi - l.midi for h, l in zip(lead, low)]
    assert semitones == [27, 27, 28], semitones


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


# ---------------------------------------------------------------------------
# has_diatonic_lockstep (#0509, operator ruling 2026-09-21: REFUSE AT THREE)
# ---------------------------------------------------------------------------

def check_lockstep_rejects_three_points_at_one_diatonic_interval() -> None:
    """MUST REJECT: three consecutive check points a constant diatonic interval apart,
    both voices moving -- the chain of rising tenths Bob refused. Two points (one
    parallel motion) is a normal consonance and must be admitted; three is doubling."""
    rising_a, rising_b = [10, 11, 12], [0, 1, 2]
    assert has_diatonic_lockstep(points_a=rising_a, points_b=rising_b)
    assert not has_diatonic_lockstep(points_a=rising_a[:2], points_b=rising_b[:2]), (
        "two points hold one interval across a single parallel motion; that is not doubling"
    )


def check_lockstep_admits_oblique_and_contrary_motion() -> None:
    """MUST ADMIT: a voice holding while the other moves (the interval changes), a voice
    held under a moving one at a constant interval only when nobody moves, and contrary
    motion. A pedal and a suspension are oblique, so they can never trip this gate."""
    assert not has_diatonic_lockstep(points_a=[10, 11, 12], points_b=[0, 0, 0]), "oblique"
    assert not has_diatonic_lockstep(points_a=[10, 10, 10], points_b=[0, 0, 0]), (
        "a held sonority is not motion, however long it lasts"
    )
    assert not has_diatonic_lockstep(points_a=[10, 11, 12], points_b=[0, -1, -2]), "contrary"


def check_lockstep_run_resets_and_is_length_sensitive() -> None:
    """A break in the chain resets the run: four points whose interval changes in the
    middle carry two runs of two, and neither reaches three."""
    assert not has_diatonic_lockstep(points_a=[10, 11, 13, 14], points_b=[0, 1, 2, 3])
    assert has_diatonic_lockstep(points_a=[10, 11, 13, 14, 15], points_b=[0, 1, 2, 3, 4])


def check_checkpoint_positions_read_the_sustaining_note() -> None:
    """A check point falling inside a held note reads THAT note's position, so an oblique
    pair reads as oblique rather than as a fresh attack."""
    events = build_voice_events(
        degrees=[1, 2], pitch_levels=[0, 1], durations=[Fraction(1, 2), Fraction(1, 2)],
        onset_offset=Fraction(0), key="C", reference_reg=CHECKER_LEAD_REGISTER)
    positions = diatonic_positions(
        degrees=[1, 2], pitch_levels=[0, 1], key="C", register=CHECKER_LEAD_REGISTER)
    got = checkpoint_positions(
        events=events, positions=positions,
        common_offsets=[Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)])
    assert got == [positions[0], positions[0], positions[1], positions[1]], got
