import logging
from fractions import Fraction

from common.domain import (
    CellStretchMap,
    EntryValidityMap,
    IntervalPoint,
    ParallelFault,
    SubjectPair,
    VoiceEvent,
)
# Semitone tables have a single home in sg_constants (#0088, A007/L017): they
# are subject_generator-wide. Re-bound to the module-level names this checker
# (and its importers) already use, so the public surface is unchanged.
from theory.sg_constants import MAJOR_SEMITONES, MINOR_SEMITONES

__all__ = [
    "CHECKER_CS_REGISTER",
    "CHECKER_LEAD_REGISTER",
    "build_voice_events",
    "check_pair",
    "check_treatment",
    "compute_cell_stretch_map",
    "compute_interval_sequence",
    "detect_parallel_faults",
    "find_common_offsets",
]


_logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

CHECKER_LEAD_REGISTER: tuple[int, int] = (60, 74)
CHECKER_CS_REGISTER: tuple[int, int] = (43, 57)
PERFECT_INTERVALS_MOD12: frozenset[int] = frozenset({0, 7})

# Root pitch classes for key parsing.
_ROOT_PITCH_CLASS: dict[str, int] = {
    "C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11,
}

# Cell stretch map constants.
CANDIDATE_DELAYS: tuple[Fraction, ...] = (
    Fraction(1, 4),
    Fraction(1, 2),
    Fraction(3, 4),
    Fraction(1, 1),
)
CANDIDATE_TRANSPOSITIONS: tuple[int, ...] = (-4, -3, -2, -1, 1, 2, 3, 4)

MIN_CELL_B_DURATION: Fraction = Fraction(1, 4)
KOPFMOTIV_FALLBACK_NOTES: int = 4


# ---------------------------------------------------------------------------
# Key parsing
# ---------------------------------------------------------------------------

def _parse_key(key: str) -> tuple[int, str]:
    """Parse a key string into (root_pitch_class, mode).

    Returns (root_pc 0-11, 'major' or 'minor').
    Convention: uppercase root = major ("C", "F#"), lowercase root + "m" = minor ("Am", "F#m").
    """
    if key.endswith("m"):
        mode = "minor"
        root_str = key[:-1]
    else:
        mode = "major"
        root_str = key

    # Extract base letter (uppercase)
    base_letter: str = root_str[0].upper()
    assert base_letter in _ROOT_PITCH_CLASS, (
        f"Unknown root letter {base_letter!r} in key {key!r}; "
        f"expected one of {sorted(_ROOT_PITCH_CLASS)}"
    )
    pc: int = _ROOT_PITCH_CLASS[base_letter]

    # Apply accidentals
    accidentals: str = root_str[1:]
    for ch in accidentals:
        if ch == "#":
            pc = (pc + 1) % 12
        elif ch == "b":
            pc = (pc - 1) % 12
        else:
            assert False, (
                f"Unknown accidental {ch!r} in key {key!r}; expected '#' or 'b'"
            )
    return pc, mode


# ---------------------------------------------------------------------------
# Pitch helpers (module-private)
# ---------------------------------------------------------------------------

def _degree_and_octave_to_midi(
    degree: int,
    octave: int,
    key: str,
) -> int:
    """Deterministic MIDI from (degree, octave, key). raise_degree_7 always False."""
    root_pc, mode = _parse_key(key=key)
    semitone_table: dict[int, int] = (
        MAJOR_SEMITONES if mode == "major" else MINOR_SEMITONES
    )
    return root_pc + semitone_table[degree] + 12 * octave


def _assign_octaves(
    degrees: list[int],
    key: str,
    register: tuple[int, int],
) -> list[int]:
    """Assign octaves so notes fall within register; first note nearest centre.

    raise_degree_7 is always False (natural minor convention).
    """
    assert len(degrees) > 0, "degrees list must not be empty"
    reg_low, reg_high = register
    centre: float = (reg_low + reg_high) / 2.0
    root_pc, mode = _parse_key(key=key)
    semitone_table: dict[int, int] = (
        MAJOR_SEMITONES if mode == "major" else MINOR_SEMITONES
    )

    octaves: list[int] = []
    prev_midi: int = 0

    for i, deg in enumerate(degrees):
        semitone_offset: int = root_pc + semitone_table[deg]
        if i == 0:
            # First note: find octave nearest register centre, within bounds.
            best_octave: int = -1
            best_dist: float = float("inf")
            # Search a reasonable octave range.
            for oct_candidate in range(0, 11):
                midi_candidate: int = semitone_offset + 12 * oct_candidate
                if reg_low <= midi_candidate <= reg_high:
                    dist: float = abs(midi_candidate - centre)
                    if dist < best_dist:
                        best_dist = dist
                        best_octave = oct_candidate
            assert best_octave >= 0, (
                f"No octave places degree {deg} (semitone offset {semitone_offset}) "
                f"within register ({reg_low}, {reg_high})"
            )
            octaves.append(best_octave)
            prev_midi = semitone_offset + 12 * best_octave
        else:
            # Subsequent notes: minimise distance from previous MIDI, within bounds.
            best_octave = -1
            best_dist = float("inf")
            for oct_candidate in range(0, 11):
                midi_candidate = semitone_offset + 12 * oct_candidate
                if reg_low <= midi_candidate <= reg_high:
                    dist = abs(midi_candidate - prev_midi)
                    if dist < best_dist:
                        best_dist = dist
                        best_octave = oct_candidate
            assert best_octave >= 0, (
                f"No octave places degree {deg} (semitone offset {semitone_offset}) "
                f"within register ({reg_low}, {reg_high})"
            )
            octaves.append(best_octave)
            prev_midi = semitone_offset + 12 * best_octave
    return octaves


# ---------------------------------------------------------------------------
# Voice event construction
# ---------------------------------------------------------------------------

def build_voice_events(
    degrees: list[int],
    durations: list[Fraction],
    onset_offset: Fraction,
    key: str,
    reference_reg: tuple[int, int],
) -> list[VoiceEvent]:
    """Build the event sequence for one voice."""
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
        events.append(VoiceEvent(
            onset=current_onset,
            end=current_onset + durations[i],
            degree=degrees[i],
            midi=midi,
        ))
        current_onset = current_onset + durations[i]
    return events


# ---------------------------------------------------------------------------
# Common offset detection
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Interval sequence
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Parallel fault detection
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Treatment dispatch
# ---------------------------------------------------------------------------

def _treatment_voice_events(
    pair: SubjectPair,
    treatment: str,
    key: str,
    stretto_offset: Fraction | None,
) -> tuple[list[VoiceEvent], list[VoiceEvent]] | None:
    """The (lead, counter) voice-event pair to check for *treatment*, or None
    when the treatment is not parallel-checked. Early-return dispatch (A001):
    one branch per checkable treatment, the unchecked tail returns None."""
    if treatment == "statement":
        assert stretto_offset is None, (
            "stretto_offset must be None for statement treatment"
        )
        return (
            build_voice_events(
                degrees=pair.subject_degrees,
                durations=pair.subject_durations,
                onset_offset=Fraction(0),
                key=key,
                reference_reg=CHECKER_LEAD_REGISTER,
            ),
            build_voice_events(
                degrees=pair.cs_degrees,
                durations=pair.cs_durations,
                onset_offset=Fraction(0),
                key=key,
                reference_reg=CHECKER_CS_REGISTER,
            ),
        )
    if treatment == "inversion":
        assert stretto_offset is None, (
            "stretto_offset must be None for inversion treatment"
        )
        anchor: int = pair.subject_degrees[0]
        inverted_degrees: list[int] = [
            ((2 * anchor - d - 1) % 7) + 1
            for d in pair.subject_degrees
        ]
        return (
            build_voice_events(
                degrees=inverted_degrees,
                durations=pair.subject_durations,
                onset_offset=Fraction(0),
                key=key,
                reference_reg=CHECKER_LEAD_REGISTER,
            ),
            build_voice_events(
                degrees=pair.cs_degrees,
                durations=pair.cs_durations,
                onset_offset=Fraction(0),
                key=key,
                reference_reg=CHECKER_CS_REGISTER,
            ),
        )
    if treatment == "stretto":
        assert stretto_offset is not None, (
            "stretto_offset must not be None for stretto treatment"
        )
        return (
            build_voice_events(
                degrees=pair.subject_degrees,
                durations=pair.subject_durations,
                onset_offset=Fraction(0),
                key=key,
                reference_reg=CHECKER_LEAD_REGISTER,
            ),
            build_voice_events(
                degrees=pair.subject_degrees,
                durations=pair.subject_durations,
                onset_offset=stretto_offset,
                key=key,
                reference_reg=CHECKER_CS_REGISTER,
            ),
        )
    return None


def check_treatment(
    pair: SubjectPair,
    treatment: str,
    key: str,
    stretto_offset: Fraction | None,
) -> list[ParallelFault]:
    """Check a (pair, treatment, key, stretto_offset) combination for parallel faults."""
    voices: tuple[list[VoiceEvent], list[VoiceEvent]] | None = _treatment_voice_events(
        pair=pair, treatment=treatment, key=key, stretto_offset=stretto_offset,
    )
    if voices is None:
        # Other treatments are not checked; return empty list.
        return []
    events_a, events_b = voices

    common: list[Fraction] = find_common_offsets(
        events_a=events_a,
        events_b=events_b,
    )
    if not common:
        return []

    points: list[IntervalPoint] = compute_interval_sequence(
        events_a=events_a,
        events_b=events_b,
        common_offsets=common,
    )
    return detect_parallel_faults(
        points=points,
        treatment=treatment,
        key=key,
        stretto_offset=stretto_offset,
    )


# ---------------------------------------------------------------------------
# Cell stretch map
# ---------------------------------------------------------------------------

def _strong_beat_offsets_in_bar(bar_length: Fraction) -> list[Fraction]:
    """Return strong-beat offsets within a bar.

    In 4/4 (bar_length=1): beats 1 and 3 -> offsets 0 and 1/2.
    In 3/4 (bar_length=3/4): beat 1 -> offset 0.
    General: offset 0 and, for even-beat metres, offset bar_length/2.
    """
    offsets: list[Fraction] = [Fraction(0)]
    half: Fraction = bar_length / 2
    # Add half-bar offset for even-beat metres (4/4, 2/4, etc.)
    if bar_length / Fraction(1, 4) >= 4:
        offsets.append(half)
    return offsets


def compute_cell_stretch_map(
    pair: SubjectPair,
) -> CellStretchMap:
    """Compute the safe (transposition, delay) pairs for cells A and B."""
    # --- Cell A extraction (Kopfmotiv) ---
    if pair.stretto_offsets:
        kopfmotiv_length: Fraction = pair.stretto_offsets[0][0]
    else:
        # Fallback: sum durations until 4 notes.
        kopfmotiv_length = sum(
            pair.subject_durations[:KOPFMOTIV_FALLBACK_NOTES],
            Fraction(0),
        )

    # Count notes until cumulative duration >= kopfmotiv_length.
    cum: Fraction = Fraction(0)
    kopfmotiv_end: int = len(pair.subject_degrees)
    for n in range(len(pair.subject_durations)):
        cum = cum + pair.subject_durations[n]
        if cum >= kopfmotiv_length:
            kopfmotiv_end = n + 1
            break

    cell_a_degrees: list[int] = pair.subject_degrees[:kopfmotiv_end]
    cell_a_durations: list[Fraction] = pair.subject_durations[:kopfmotiv_end]

    # --- Cell A clean set ---
    cell_a_clean: set[tuple[int, Fraction]] = _compute_cell_clean(
        cell_degrees=cell_a_degrees,
        cell_durations=cell_a_durations,
    )

    # --- Cell B extraction ---
    strong_offsets: list[Fraction] = _strong_beat_offsets_in_bar(
        bar_length=pair.bar_length,
    )
    cell_b_degrees: list[int] | None = None
    cell_b_durations: list[Fraction] | None = None

    # Work backwards from end of subject to find a strong-beat boundary.
    n_notes: int = len(pair.subject_degrees)
    boundary_idx: int = -1
    for idx in range(n_notes - 1, 0, -1):
        onset: Fraction = sum(pair.subject_durations[:idx], Fraction(0))
        bar_offset: Fraction = onset % pair.bar_length
        if bar_offset in strong_offsets:
            boundary_idx = idx
            break

    if boundary_idx > 0:
        cell_b_degrees = pair.subject_degrees[boundary_idx:]
        cell_b_durations = pair.subject_durations[boundary_idx:]
        cell_b_total: Fraction = sum(cell_b_durations, Fraction(0))
        if cell_b_total < MIN_CELL_B_DURATION:
            cell_b_degrees = None
            cell_b_durations = None

    # --- Cell B clean set ---
    cell_b_clean_set: frozenset[tuple[int, Fraction]] | None = None
    if cell_b_degrees is not None and cell_b_durations is not None:
        cell_b_clean_set = frozenset(_compute_cell_clean(
            cell_degrees=cell_b_degrees,
            cell_durations=cell_b_durations,
        ))

    return CellStretchMap(
        cell_a_clean=frozenset(cell_a_clean),
        cell_b_clean=cell_b_clean_set,
    )


def _compute_cell_clean(
    cell_degrees: list[int],
    cell_durations: list[Fraction],
) -> set[tuple[int, Fraction]]:
    """Compute clean (transposition, delay) pairs for a cell."""
    clean: set[tuple[int, Fraction]] = set()
    for t in CANDIDATE_TRANSPOSITIONS:
        for d in CANDIDATE_DELAYS:
            transposed_degrees: list[int] = [
                ((deg - 1 + t) % 7) + 1 for deg in cell_degrees
            ]
            events_a: list[VoiceEvent] = build_voice_events(
                degrees=cell_degrees,
                durations=cell_durations,
                onset_offset=Fraction(0),
                key="C",
                reference_reg=CHECKER_LEAD_REGISTER,
            )
            events_b: list[VoiceEvent] = build_voice_events(
                degrees=transposed_degrees,
                durations=cell_durations,
                onset_offset=d,
                key="C",
                reference_reg=CHECKER_CS_REGISTER,
            )
            common: list[Fraction] = find_common_offsets(
                events_a=events_a,
                events_b=events_b,
            )
            if not common:
                continue
            points: list[IntervalPoint] = compute_interval_sequence(
                events_a=events_a,
                events_b=events_b,
                common_offsets=common,
            )
            faults: list[ParallelFault] = detect_parallel_faults(
                points=points,
                treatment="cell_stretto",
                key="C",
                stretto_offset=d,
            )
            if not faults:
                clean.add((t, d))
    return clean


# ---------------------------------------------------------------------------
# check_pair
# ---------------------------------------------------------------------------

def check_pair(
    pair: SubjectPair,
    keys: list[str],
) -> EntryValidityMap:
    """Check all (treatment, key, stretto_offset) combinations for parallel faults."""
    all_faults: list[ParallelFault] = []

    for key in keys:
        for treatment in ("statement", "inversion"):
            faults: list[ParallelFault] = check_treatment(
                pair=pair,
                treatment=treatment,
                key=key,
                stretto_offset=None,
            )
            all_faults.extend(faults)

        for stretto_offset_val, _quality in pair.stretto_offsets:
            faults = check_treatment(
                pair=pair,
                treatment="stretto",
                key=key,
                stretto_offset=stretto_offset_val,
            )
            all_faults.extend(faults)

    # Deduplicate and sort.
    seen: set[tuple] = set()
    unique_faults: list[ParallelFault] = []
    for f in all_faults:
        key_tuple = (
            f.onset_from, f.onset_to, f.interval_st,
            f.treatment, f.key, f.stretto_offset,
        )
        if key_tuple not in seen:
            seen.add(key_tuple)
            unique_faults.append(f)

    sorted_faults: list[ParallelFault] = sorted(
        unique_faults,
        key=lambda f: (f.onset_from, f.treatment, f.key),
    )
    return EntryValidityMap(faults=tuple(sorted_faults))
