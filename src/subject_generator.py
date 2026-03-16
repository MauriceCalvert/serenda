import logging
import random
from dataclasses import replace
from fractions import Fraction

from src.answer_generator import generate_answer as _generate_answer
from src.domain import (
    GeneratedSubjectPair,
    ResolvedBrief,
    SubjectZones,
)
from src.stretto_constraints import evaluate_offset as _evaluate_stretto_offset


# ---------------------------------------------------------------------------
# Constants (T4)
# ---------------------------------------------------------------------------

MAX_LAYER2_RETRIES:   int = 200
MAX_RELAXATION_STEPS: int = 3
KOPFMOTIV_SPAN_FUGUE: int = 5
KOPFMOTIV_SPAN_INV:   int = 9
SAFE_STEP_INTERVALS:  tuple[int, ...] = (1, 2)
SAFE_LEAP_INTERVALS:  tuple[int, ...] = (3, 4)
TONIC_MAX_RECURRENCE: int = 2

# ---------------------------------------------------------------------------
# Data tables (T5)
# ---------------------------------------------------------------------------

# Chord tones per Roman numeral, from subject_architecture.md section 20.
CHORD_TONES: dict[str, frozenset[int]] = {
    # Major
    "I":   frozenset({1, 3, 5}),
    "I6":  frozenset({1, 3, 5}),
    "ii":  frozenset({2, 4, 6}),
    "IV":  frozenset({4, 6, 1}),
    "V":   frozenset({5, 7, 2}),
    "V6":  frozenset({5, 7, 2}),
    "vi":  frozenset({6, 1, 3}),
    # Minor
    "i":   frozenset({1, 3, 5}),
    "dim": frozenset({2, 4, 6}),
    "III": frozenset({3, 5, 7}),
    "iv":  frozenset({4, 6, 1}),
    "v":   frozenset({5, 7, 2}),
    "VI":  frozenset({6, 1, 3}),
    "VII": frozenset({7, 2, 4}),
}

# Valid chord progressions for Layer 1.
MAJOR_PROGRESSIONS: dict[str, list[str]] = {
    "I":  ["ii", "IV", "V", "vi"],
    "ii": ["V", "I"],
    "IV": ["V", "I", "ii"],
    "V":  ["I", "vi"],
    "vi": ["ii", "IV", "V"],
}

MINOR_PROGRESSIONS: dict[str, list[str]] = {
    "i":   ["III", "iv", "V", "VI"],
    "III": ["iv", "V", "VI"],
    "iv":  ["V", "i", "VI"],
    "V":   ["i", "VI"],
    "VI":  ["iv", "V"],
}

# Consonant diatonic intervals (mod 7): unison=0, 3rd=2, 5th=4, 6th=5.
CONSONANT_INTERVAL_CLASSES: frozenset[int] = frozenset({0, 2, 4, 5})

# Semitone offsets from tonic for each diatonic degree, by mode.
MAJOR_SEMITONES: dict[int, int] = {1: 0, 2: 2, 3: 4, 4: 5, 5: 7, 6: 9, 7: 11}
MINOR_SEMITONES: dict[int, int] = {1: 0, 2: 2, 3: 3, 4: 5, 5: 7, 6: 8, 7: 10}

# Tonic / dominant regions for answer-type detection.
TONIC_REGION:    frozenset[int] = frozenset({1, 2, 3, 4})
DOMINANT_REGION: frozenset[int] = frozenset({5, 6, 7})

# Valid note durations (whole-note units).
VALID_DURATIONS: frozenset[Fraction] = frozenset({
    Fraction(2, 1), Fraction(3, 2), Fraction(1, 1), Fraction(3, 4),
    Fraction(1, 2), Fraction(3, 8), Fraction(1, 4), Fraction(3, 16),
    Fraction(1, 8), Fraction(3, 32), Fraction(1, 16), Fraction(1, 32),
})

# T6 constants.
SLOTS_PER_WHOLE_NOTE:  int = 16  # 4 crotchets * 4 X2-tick slots/crotchet
CHECKER_OCTAVE:        int = 4   # reference octave for stretto check
KOPFMOTIV_BASE_UNIT:   Fraction = Fraction(1, 8)  # quaver: Kopfmotiv note-count unit
HARMONIC_RHYTHM_ORDER: tuple[str, ...] = ("beat", "half_bar", "bar")

# T7a constants.
CS_MIN_NOTE_DURATION: Fraction = Fraction(1, 16)

# T7c constants.
CODETTA_SHORT_THRESHOLD: int = 4   # notes; 1 bar if <= this, else 2 bars
CODETTA_MAX_BARS: int = 2

# Note density: base duration per rhythm_density level.
# "running" archetype fills with equal values at this resolution.
DENSITY_BASE_DURATION: dict[str, Fraction] = {
    "dense":    Fraction(1, 16),  # semiquaver
    "moderate": Fraction(1, 8),   # quaver
    "sparse":   Fraction(1, 4),   # crotchet
}

_logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _slots_per_bar(harmonic_rhythm: str, metre: tuple[int, int]) -> int:
    """Return the number of harmonic-rhythm slots per bar."""
    if harmonic_rhythm == "bar":
        return 1
    if harmonic_rhythm == "half_bar":
        return 2
    if harmonic_rhythm == "beat":
        return metre[0]
    assert False, f"Unknown harmonic_rhythm: {harmonic_rhythm!r}; expected bar|half_bar|beat"


def _bar_length(metre: tuple[int, int]) -> Fraction:
    """Return bar duration in whole-note units."""
    return Fraction(metre[0], metre[1])


def _safe_intervals_for_distance(dist: int) -> frozenset[int]:
    """Return the set of interval classes (mod 7) that are safe at *dist*."""
    safe: set[int] = set()
    for i in range(7):
        inv: int = (dist - i) % 7
        if i in CONSONANT_INTERVAL_CLASSES and inv in CONSONANT_INTERVAL_CLASSES:
            safe.add(i)
    return frozenset(safe)


def _combined_safe_intervals(distances: list[int]) -> frozenset[int]:
    """Intersection of safe-interval sets across all inversion distances."""
    if not distances:
        return CONSONANT_INTERVAL_CLASSES
    result: frozenset[int] = _safe_intervals_for_distance(distances[0])
    for d in distances[1:]:
        result = result & _safe_intervals_for_distance(d)
    return result


def _has_consonant_pair(
    degree: int,
    chord_tones: frozenset[int],
    safe_set: frozenset[int],
) -> bool:
    """True if *degree* can form a safe interval with some chord tone."""
    for other in chord_tones:
        if (degree - other) % 7 in safe_set:
            return True
    return False


def _semitones(degree: int, mode: str) -> int:
    """Semitone offset from tonic for a diatonic degree."""
    table: dict[int, int] = MAJOR_SEMITONES if mode == "major" else MINOR_SEMITONES
    return table[degree]


def _wrap_degree(d: int) -> int:
    """Wrap a raw degree value into [1, 7]."""
    return ((d - 1) % 7) + 1


def _zone_durations(
    brief: ResolvedBrief,
    length_bars: int,
) -> dict[str, Fraction]:
    """Compute total duration (whole-note units) per zone."""
    bl: Fraction = _bar_length(metre=brief.metre)
    total: Fraction = bl * length_bars
    kopfmotiv_dur: Fraction = brief.kopfmotiv_length
    kadenz_dur: Fraction = bl  # last bar
    fortspinnung_dur: Fraction = total - kopfmotiv_dur - kadenz_dur
    if fortspinnung_dur < Fraction(0):
        fortspinnung_dur = Fraction(0)
    result: dict[str, Fraction] = {
        "kopfmotiv": kopfmotiv_dur,
        "fortspinnung": fortspinnung_dur,
        "kadenz": kadenz_dur,
    }
    return result


def _chord_at_onset(
    onset: Fraction,
    harmonic_slots: list[str],
    brief: ResolvedBrief,
) -> str:
    """Return the chord active at *onset* from the harmonic slot grid."""
    bl: Fraction = _bar_length(metre=brief.metre)
    spb: int = _slots_per_bar(
        harmonic_rhythm=brief.harmonic_rhythm,
        metre=brief.metre,
    )
    slot_dur: Fraction = bl / spb
    idx: int = min(int(onset / slot_dur), len(harmonic_slots) - 1)
    return harmonic_slots[idx]


def _zone_note_counts(
    brief: ResolvedBrief,
    length_bars: int,
) -> dict[str, int]:
    """Compute notes per zone from rhythm_density and zone durations."""
    base_dur: Fraction = DENSITY_BASE_DURATION[brief.rhythm_density]
    zd: dict[str, Fraction] = _zone_durations(
        brief=brief,
        length_bars=length_bars,
    )
    result: dict[str, int] = {}
    for zone, dur in zd.items():
        if dur <= Fraction(0):
            result[zone] = 0
        else:
            result[zone] = max(1, int(dur / base_dur))
    return result


def _strong_beat_onsets_in_range(
    start: Fraction,
    end: Fraction,
    metre: tuple[int, int],
) -> list[Fraction]:
    """Return all metrical strong-beat onsets in [start, end)."""
    bl: Fraction = _bar_length(metre=metre)
    beat_unit: Fraction = Fraction(1, metre[1])
    strong_step: Fraction = beat_unit * 2
    first_bar: int = int(start / bl)
    last_bar: int = int((end - Fraction(1, 1000000)) / bl) if end > Fraction(0) else 0
    result: list[Fraction] = []
    for bar in range(first_bar, last_bar + 1):
        bar_onset: Fraction = bl * bar
        beat: Fraction = Fraction(0)
        while beat < bl:
            t: Fraction = bar_onset + beat
            if start <= t < end:
                result.append(t)
            beat += strong_step
    return result


def _is_consonant_at_all_distances(degree: int, distances: list[int]) -> bool:
    """True if degree is consonant at every inversion distance simultaneously."""
    safe: frozenset[int] = _combined_safe_intervals(distances=distances)
    return ((degree - 1) % 7) in safe


def _is_strong_beat_onset(onset: Fraction, metre: tuple[int, int]) -> bool:
    """True if onset falls on a strong beat (beats 1 and 3 in 4/4)."""
    bl: Fraction = _bar_length(metre=metre)
    beat_unit: Fraction = Fraction(1, metre[1])
    bar_offset: Fraction = onset % bl
    beat_pos: Fraction = bar_offset / beat_unit
    if beat_pos != int(beat_pos):
        return False
    return int(beat_pos) % 2 == 0


def _duration_to_slots(dur: Fraction) -> int:
    """Convert whole-note duration to X2-tick slots (crotchet = 4 slots)."""
    slots: Fraction = dur * SLOTS_PER_WHOLE_NOTE
    assert slots == int(slots), (
        f"Duration {dur} does not convert to integer slots; "
        f"result {slots} is not integral"
    )
    return int(slots)


def _degree_to_midi(degree: int, mode: str) -> int:
    """Convert diatonic degree to MIDI pitch in checker reference register."""
    semitone: int = _semitones(degree=degree, mode=mode)
    return (CHECKER_OCTAVE + 1) * 12 + semitone


# ---------------------------------------------------------------------------
# CS1 helpers (T7a)
# ---------------------------------------------------------------------------


def _has_leap_crossing(degrees: list[int]) -> bool:
    """True if any consecutive pair leaps across the tonic-dominant boundary."""
    for k in range(len(degrees) - 1):
        d_k: int = degrees[k]
        d_next: int = degrees[k + 1]
        lo: int = min(d_k, d_next)
        hi: int = max(d_k, d_next)
        if lo <= 3 and hi >= 6 and d_k not in (4, 5) and d_next not in (4, 5):
            return True
    return False


def _build_onset_list(durations: list[Fraction]) -> list[Fraction]:
    """Return cumulative onset positions for a duration sequence."""
    onsets: list[Fraction] = []
    pos: Fraction = Fraction(0)
    for dur in durations:
        onsets.append(pos)
        pos += dur
    return onsets


def _degree_sounding_at(
    position: Fraction,
    onsets: list[Fraction],
    degrees: list[int],
) -> int:
    """Return the degree of the note sounding at *position*."""
    result_idx: int = 0
    for i, onset in enumerate(onsets):
        if onset <= position:
            result_idx = i
        else:
            break
    return degrees[result_idx]


def _cs_note_count(
    subj_count: int,
    subject_durs_in_slot: list[Fraction],
    slot_duration: Fraction,
) -> int:
    """Compute CS note count for one slot (complementary density)."""
    if subj_count <= 1:
        return 1

    all_equal: bool = len(set(subject_durs_in_slot)) == 1
    short_threshold: Fraction = Fraction(1, 8)
    if all_equal and subject_durs_in_slot[0] <= short_threshold:
        # Running short notes: CS uses half as many (longer values).
        cs_count: int = max(1, subj_count // 2)
    else:
        # Longer values: CS uses twice as many (shorter values).
        cs_count = subj_count * 2

    # Cap at notes that would produce durations below CS_MIN_NOTE_DURATION.
    max_notes: int = max(1, int(slot_duration / CS_MIN_NOTE_DURATION))
    return min(cs_count, max_notes)


def _cs_slot_durations(
    cs_count: int,
    slot_duration: Fraction,
) -> list[Fraction]:
    """Generate CS durations for one slot using long-short pairs for interlock."""
    if cs_count == 1:
        return [_nearest_valid_duration(dur=slot_duration)]

    if cs_count % 2 == 0:
        # Long-short pairs: avoids consecutive strong-beat collisions.
        pair_dur: Fraction = slot_duration / (cs_count // 2)
        long_val: Fraction = _nearest_valid_duration(
            dur=pair_dur * Fraction(3, 4),
        )
        short_val: Fraction = _nearest_valid_duration(
            dur=pair_dur * Fraction(1, 4),
        )
        durations: list[Fraction] = []
        for _ in range(cs_count // 2):
            durations.append(long_val)
            durations.append(short_val)
        return durations

    # Odd count: equal values.
    equal_dur: Fraction = _nearest_valid_duration(
        dur=slot_duration / cs_count,
    )
    return [equal_dur] * cs_count


def _enforce_cs_interlock(
    cs_durations: list[Fraction],
    subject_onsets: list[Fraction],
    metre: tuple[int, int],
) -> list[Fraction]:
    """Break consecutive simultaneous strong-beat attacks by swapping durations.

    Scans for pairs of consecutive strong beats where both subject and CS
    attack simultaneously.  When found, swaps the CS note at the collision
    with its predecessor, shifting the onset away from the strong beat.
    If swap does not help, merges the two notes into one (reducing note count).
    Single forward pass — no iterative fixing (X002).
    """
    result: list[Fraction] = list(cs_durations)
    subj_strong: set[Fraction] = {
        o for o in subject_onsets
        if _is_strong_beat_onset(onset=o, metre=metre)
    }

    # Pre-compute strong-beat grid spacing.
    beat_unit: Fraction = Fraction(1, metre[1])
    strong_beat_step: Fraction = beat_unit * 2  # beats 0,2,4... in beat units

    prev_simultaneous_onset: Fraction | None = None
    fix_indices: list[int] = []

    cs_onsets: list[Fraction] = _build_onset_list(durations=result)
    for i, cs_onset in enumerate(cs_onsets):
        if not _is_strong_beat_onset(onset=cs_onset, metre=metre):
            continue
        if cs_onset not in subj_strong:
            prev_simultaneous_onset = None
            continue

        # This is a simultaneous strong-beat attack.
        if (
            prev_simultaneous_onset is not None
            and cs_onset - prev_simultaneous_onset == strong_beat_step
        ):
            fix_indices.append(i)
            prev_simultaneous_onset = None  # reset to avoid chain fixes
        else:
            prev_simultaneous_onset = cs_onset

    # Apply fixes from right to left so indices stay valid.
    for idx in reversed(fix_indices):
        assert idx > 0, (
            f"Cannot fix CS note at index 0 (onset {cs_onsets[idx]})"
        )
        # Try swap: exchange durations of notes at idx-1 and idx.
        if result[idx - 1] != result[idx]:
            result[idx - 1], result[idx] = result[idx], result[idx - 1]
            # Verify the swap actually moved the onset off the strong beat.
            new_onsets: list[Fraction] = _build_onset_list(durations=result)
            new_onset: Fraction = new_onsets[idx]
            if (
                _is_strong_beat_onset(onset=new_onset, metre=metre)
                and new_onset in subj_strong
            ):
                # Swap didn't help; revert and merge instead.
                result[idx - 1], result[idx] = result[idx], result[idx - 1]
                result[idx - 1] = result[idx - 1] + result[idx]
                # Split merged duration into valid parts if needed.
                result[idx - 1:idx + 1] = _split_to_valid(
                    dur=result[idx - 1],
                )
        else:
            # Equal durations: merge is the only option.
            result[idx - 1] = result[idx - 1] + result[idx]
            result[idx - 1:idx + 1] = _split_to_valid(dur=result[idx - 1])

    return result


def _split_to_valid(dur: Fraction) -> list[Fraction]:
    """Return *dur* as one or two valid durations summing exactly to *dur*."""
    if dur in VALID_DURATIONS:
        return [dur]
    # Try splitting into two valid durations.
    for v in sorted(VALID_DURATIONS, reverse=True):
        remainder: Fraction = dur - v
        if remainder > Fraction(0) and remainder in VALID_DURATIONS:
            return [v, remainder]
    # Fallback: nearest valid (total may shift; _fix_cs_total_duration corrects).
    return [_nearest_valid_duration(dur=dur)]


def _fix_cs_total_duration(
    cs_durations: list[Fraction],
    target: Fraction,
) -> list[Fraction]:
    """Adjust last CS duration so the total matches *target*."""
    result: list[Fraction] = list(cs_durations)
    if sum(result) == target:
        return result

    remainder: Fraction = target - sum(result[:-1])
    assert remainder > Fraction(0), (
        f"CS durations before last note already exceed target: "
        f"{sum(result[:-1])} > {target}"
    )
    if remainder in VALID_DURATIONS:
        result[-1] = remainder
    else:
        # Extend to next valid duration above the remainder.
        above: list[Fraction] = sorted(
            v for v in VALID_DURATIONS if v >= remainder
        )
        result[-1] = above[0] if above else _nearest_valid_duration(
            dur=remainder,
        )
    return result


def _least_faulty_chord_tones(
    chord_tones: frozenset[int],
    subj_deg: int,
    cs1_deg: int,
    safe_subj_cs2: frozenset[int],
    safe_cs1_cs2: frozenset[int],
) -> list[int]:
    """Return chord tones sorted by fewest distance violations (for CS2 fallback)."""
    scored: list[tuple[int, int]] = []
    for c in chord_tones:
        faults: int = 0
        if (subj_deg - c) % 7 not in safe_subj_cs2:
            faults += 1
        if (cs1_deg - c) % 7 not in safe_cs1_cs2:
            faults += 1
        scored.append((faults, c))
    scored.sort(key=lambda x: x[0])
    best_faults: int = scored[0][0]
    return [c for f, c in scored if f == best_faults]


def _fill_cs_degrees(
    strong_indices: list[int],
    strong_degrees: list[int],
    total_notes: int,
    is_minor: bool,
    rng: random.Random,
) -> list[int]:
    """Fill CS degrees: strong-beat degrees plus weak-beat passing tones."""
    degrees: list[int] = [0] * total_notes
    n_strong: int = len(strong_indices)

    # Handle notes before the first strong beat (if any).
    for k in range(strong_indices[0]):
        degrees[k] = strong_degrees[0]

    for seg_idx in range(n_strong):
        seg_start: int = strong_indices[seg_idx]
        seg_end: int = (
            strong_indices[seg_idx + 1]
            if seg_idx + 1 < n_strong
            else total_notes
        )

        d_start: int = strong_degrees[seg_idx]
        d_end: int = (
            strong_degrees[seg_idx + 1]
            if seg_idx + 1 < n_strong
            else strong_degrees[seg_idx]
        )

        degrees[seg_start] = d_start
        n_weak: int = seg_end - seg_start - 1
        if n_weak > 0:
            weak: list[int] = _generate_weak_beats(
                d_start=d_start,
                d_end=d_end,
                n_weak=n_weak,
                is_minor=is_minor,
                zone_is_kadenz=False,
                rng=rng,
            )
            for k, w in enumerate(weak):
                degrees[seg_start + 1 + k] = w

    return degrees


# ---------------------------------------------------------------------------
# detect_answer_type  (T5)
# ---------------------------------------------------------------------------

def detect_answer_type(
    degrees: list[int],
    opening_degree: int,
) -> tuple[str, list[tuple[int, int]]]:
    """Detect whether the answer is tonal or real and return the mutation list."""
    assert opening_degree in (1, 5), (
        f"opening_degree must be 1 or 5, got {opening_degree}"
    )

    # Determine which region the subject starts in.
    if opening_degree == 1:
        other_region: frozenset[int] = DOMINANT_REGION
        delta: int = -1
    else:
        other_region = TONIC_REGION
        delta = 1

    # Scan for leap crossings (both 4 and 5 skipped).
    for k in range(len(degrees) - 1):
        d_k: int = degrees[k]
        d_next: int = degrees[k + 1]
        lo: int = min(d_k, d_next)
        hi: int = max(d_k, d_next)
        if lo <= 3 and hi >= 6 and d_k not in (4, 5) and d_next not in (4, 5):
            raise ValueError(
                "subject has leap crossing tonic-dominant boundary; regenerate"
            )

    # Find first crossing into the other region.
    for i, deg in enumerate(degrees):
        if deg in other_region:
            return ("tonal", [(i, delta)])

    return ("real", [])


# ---------------------------------------------------------------------------
# compute_zone_boundaries  (T5)
# ---------------------------------------------------------------------------

def compute_zone_boundaries(
    brief: ResolvedBrief,
    length_bars: int,
) -> SubjectZones:
    """Compute SubjectZones from brief.kopfmotiv_length and length_bars."""
    bl: Fraction = _bar_length(metre=brief.metre)
    spb: int = _slots_per_bar(
        harmonic_rhythm=brief.harmonic_rhythm,
        metre=brief.metre,
    )
    total_slots: int = length_bars * spb

    # Kopfmotiv: ceil(kopfmotiv_bars * slots_per_bar), at least 1.
    kopfmotiv_bars: Fraction = brief.kopfmotiv_length / bl
    raw_kopfmotiv_slots: Fraction = kopfmotiv_bars * spb
    kopfmotiv_end: int = max(1, int(raw_kopfmotiv_slots))
    if raw_kopfmotiv_slots > kopfmotiv_end:
        kopfmotiv_end += 1  # ceiling

    # Kadenz: last bar.
    kadenz_slots: int = spb
    kadenz_start: int = total_slots - kadenz_slots

    # Fortspinnung: between kopfmotiv and kadenz.
    fortspinnung_end: int = max(kopfmotiv_end, kadenz_start)

    return SubjectZones(
        kopfmotiv_end=kopfmotiv_end,
        fortspinnung_end=fortspinnung_end,
        kadenz_end=total_slots,
        codetta_end=None,
    )


# ---------------------------------------------------------------------------
# Layer 1: build_harmonic_skeleton  (T5)
# ---------------------------------------------------------------------------

def build_harmonic_skeleton(
    brief: ResolvedBrief,
    length_bars: int,
    rng: random.Random,
) -> list[str]:
    """Assign an implied chord to each harmonic-rhythm slot."""
    assert length_bars >= brief.subject_length_bars[0], (
        f"length_bars {length_bars} < min {brief.subject_length_bars[0]}"
    )
    assert length_bars <= brief.subject_length_bars[1], (
        f"length_bars {length_bars} > max {brief.subject_length_bars[1]}"
    )

    spb: int = _slots_per_bar(
        harmonic_rhythm=brief.harmonic_rhythm,
        metre=brief.metre,
    )
    total_slots: int = length_bars * spb

    tonic: str = "I" if brief.mode == "major" else "i"
    dominant: str = "V"
    progressions: dict[str, list[str]] = (
        MAJOR_PROGRESSIONS if brief.mode == "major" else MINOR_PROGRESSIONS
    )

    if total_slots == 1:
        return [tonic]
    if total_slots == 2:
        return [tonic, dominant]

    skeleton: list[str] = [tonic]
    for slot_idx in range(1, total_slots - 1):
        current: str = skeleton[-1]
        candidates: list[str] = list(progressions.get(current, [tonic]))

        # Penultimate slot: prefer chords that can reach V.
        if slot_idx == total_slots - 2:
            can_reach: list[str] = [
                c for c in candidates
                if dominant in progressions.get(c, [])
            ]
            if can_reach:
                candidates = can_reach

        skeleton.append(rng.choice(candidates))

    skeleton.append(dominant)
    return skeleton


# ---------------------------------------------------------------------------
# Layer 2: select_strong_beat_degrees  (T5)
# ---------------------------------------------------------------------------

def select_strong_beat_degrees(
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    zone_onset: Fraction,
    zone_end: Fraction,
    zone: str,
    rng: random.Random,
) -> list[int]:
    """Select a consonant degree for each metrical strong beat in [zone_onset, zone_end)."""
    assert zone in ("kopfmotiv", "fortspinnung", "kadenz"), (
        f"zone must be kopfmotiv|fortspinnung|kadenz, got {zone!r}"
    )
    strong_onsets: list[Fraction] = _strong_beat_onsets_in_range(
        start=zone_onset,
        end=zone_end,
        metre=brief.metre,
    )
    if not strong_onsets:
        return []
    safe_set: frozenset[int] = _combined_safe_intervals(brief.inversion_distances)
    max_span: int = (
        KOPFMOTIV_SPAN_FUGUE
        if brief.stretto in ("required", "expected")
        else KOPFMOTIV_SPAN_INV
    )
    semitone_table: dict[int, int] = (
        MAJOR_SEMITONES if brief.mode == "major" else MINOR_SEMITONES
    )
    degrees: list[int] = []
    tonic_count: int = 0
    mid_point: int = len(strong_onsets) // 2
    for beat_idx, onset in enumerate(strong_onsets):
        chord: str = _chord_at_onset(
            onset=onset,
            harmonic_slots=harmonic_slots,
            brief=brief,
        )
        assert chord in CHORD_TONES, (
            f"Unknown chord {chord!r} at onset {onset}; "
            f"add it to CHORD_TONES or fix the harmonic skeleton"
        )
        tones: frozenset[int] = CHORD_TONES[chord]
        candidates: list[int] = [
            d for d in tones
            if _has_consonant_pair(degree=d, chord_tones=tones, safe_set=safe_set)
        ]
        # Kopfmotiv: first beat pinned to opening_degree; span constraint.
        if zone == "kopfmotiv":
            if beat_idx == 0:
                candidates = [brief.opening_degree]
            elif degrees:
                opening_st: int = semitone_table[degrees[0]]
                candidates = [
                    d for d in candidates
                    if abs(semitone_table[d] - opening_st) <= max_span
                ]
        # Kadenz: last beat must close on degree 2 or 5 (or 1 if modulating).
        if zone == "kadenz" and beat_idx == len(strong_onsets) - 1:
            closing_degrees: set[int] = {2, 5}
            if brief.subject_modulates:
                closing_degrees.add(1)
            candidates = [d for d in candidates if d in closing_degrees]
        # Tonic recurrence (section 10).
        if zone != "kadenz" and 1 in candidates:
            if tonic_count >= TONIC_MAX_RECURRENCE:
                candidates = [d for d in candidates if d != 1]
            elif tonic_count >= 1 and beat_idx < mid_point:
                candidates = [d for d in candidates if d != 1]
        if not candidates:
            raise ValueError(
                f"No valid degree at onset {onset} "
                f"(chord={chord}, zone={zone}). Layer 2 exhausted."
            )
        chosen: int = rng.choice(candidates)
        degrees.append(chosen)
        if chosen == 1 and zone != "kadenz":
            tonic_count += 1
    return degrees


# ---------------------------------------------------------------------------
# Layer 3: apply_rhythmic_archetype  (T5)
# ---------------------------------------------------------------------------

def apply_rhythmic_archetype(
    brief: ResolvedBrief,
    length_bars: int,
    zone_note_counts: dict[str, int],
    rng: random.Random,
) -> dict[str, list[Fraction]]:
    """Fill the beat grid with note durations for each zone per the rhythmic archetype."""
    archetype: str = brief.rhythmic_archetype
    zd: dict[str, Fraction] = _zone_durations(brief=brief, length_bars=length_bars)
    bl: Fraction = _bar_length(metre=brief.metre)
    result: dict[str, list[Fraction]] = {}

    for zone_name in ("kopfmotiv", "fortspinnung", "kadenz"):
        count: int = zone_note_counts.get(zone_name, 0)
        if count == 0:
            result[zone_name] = []
            continue

        dur: Fraction = zd[zone_name]
        durations: list[Fraction] = _fill_zone_rhythm(
            archetype=archetype,
            zone_name=zone_name,
            zone_duration=dur,
            note_count=count,
            bar_length=bl,
            rng=rng,
        )
        assert len(durations) == count, (
            f"Zone {zone_name}: produced {len(durations)} durations, "
            f"expected {count}"
        )
        result[zone_name] = durations

    # Codetta (if present in zone_note_counts).
    codetta_count: int = zone_note_counts.get("codetta", 0)
    if codetta_count > 0:
        codetta_dur: Fraction = bl  # default 1 bar
        result["codetta"] = _fill_zone_rhythm(
            archetype="running",
            zone_name="codetta",
            zone_duration=codetta_dur,
            note_count=codetta_count,
            bar_length=bl,
            rng=rng,
        )

    # Assert all durations valid (L006).
    for zone_name, durs in result.items():
        for i, d in enumerate(durs):
            assert d in VALID_DURATIONS, (
                f"Zone {zone_name}[{i}]: duration {d} not in VALID_DURATIONS. "
                f"Adjust the rhythmic archetype logic."
            )

    # Fortspinnung internal boundary requirement (section 18).
    _assert_fortspinnung_boundary(
        result=result,
        bar_length=bl,
    )

    return result


def _fill_zone_rhythm(
    archetype: str,
    zone_name: str,
    zone_duration: Fraction,
    note_count: int,
    bar_length: Fraction,
    rng: random.Random,
) -> list[Fraction]:
    """Produce *note_count* durations summing to *zone_duration*."""
    if note_count <= 0:
        return []

    if archetype == "running" or zone_name == "codetta":
        return _running_rhythm(
            zone_duration=zone_duration,
            note_count=note_count,
        )

    if archetype == "dotted":
        return _dotted_rhythm(
            zone_duration=zone_duration,
            note_count=note_count,
        )

    if archetype == "suspensive":
        if zone_name == "kadenz":
            # Kadenz returns to straight values.
            return _running_rhythm(
                zone_duration=zone_duration,
                note_count=note_count,
            )
        return _suspensive_rhythm(
            zone_duration=zone_duration,
            note_count=note_count,
            bar_length=bar_length,
        )

    if archetype == "mixed":
        if zone_name == "kopfmotiv":
            return _running_rhythm(
                zone_duration=zone_duration,
                note_count=note_count,
            )
        return _running_rhythm(
            zone_duration=zone_duration,
            note_count=note_count,
        )

    # Fallback for unknown archetypes.
    return _running_rhythm(
        zone_duration=zone_duration,
        note_count=note_count,
    )


def _running_rhythm(
    zone_duration: Fraction,
    note_count: int,
) -> list[Fraction]:
    """Equal-value rhythm: all notes same duration."""
    unit: Fraction = zone_duration / note_count
    # Snap to nearest valid duration.
    unit = _nearest_valid_duration(dur=unit)
    return [unit] * note_count


def _dotted_rhythm(
    zone_duration: Fraction,
    note_count: int,
) -> list[Fraction]:
    """Long-short pairs: dotted value + short value."""
    assert note_count % 2 == 0, (
        f"Dotted rhythm requires even note_count, got {note_count}"
    )
    pair_dur: Fraction = zone_duration / (note_count // 2)
    long_val: Fraction = pair_dur * Fraction(3, 4)
    short_val: Fraction = pair_dur * Fraction(1, 4)
    long_val = _nearest_valid_duration(dur=long_val)
    short_val = _nearest_valid_duration(dur=short_val)
    durations: list[Fraction] = []
    for _ in range(note_count // 2):
        durations.append(long_val)
        durations.append(short_val)
    return durations


def _suspensive_rhythm(
    zone_duration: Fraction,
    note_count: int,
    bar_length: Fraction,
) -> list[Fraction]:
    """Short-long pairs (quaver + dotted crotchet feel)."""
    assert note_count % 2 == 0, (
        f"Suspensive rhythm requires even note_count, got {note_count}"
    )
    pair_dur: Fraction = zone_duration / (note_count // 2)
    short_val: Fraction = pair_dur * Fraction(1, 3)
    long_val: Fraction = pair_dur * Fraction(2, 3)
    short_val = _nearest_valid_duration(dur=short_val)
    long_val = _nearest_valid_duration(dur=long_val)
    durations: list[Fraction] = []
    for _ in range(note_count // 2):
        durations.append(short_val)
        durations.append(long_val)
    return durations


def _nearest_valid_duration(dur: Fraction) -> Fraction:
    """Return the valid duration closest to *dur*."""
    return min(VALID_DURATIONS, key=lambda v: abs(v - dur))


def _assert_fortspinnung_boundary(
    result: dict[str, list[Fraction]],
    bar_length: Fraction,
) -> None:
    """Assert fortspinnung has at least one internal strong-beat onset (section 18)."""
    fort_durs: list[Fraction] = result.get("fortspinnung", [])
    if not fort_durs:
        return  # empty fortspinnung — no constraint applies

    beat_unit: Fraction = bar_length / 4  # quarter-note beat in 4/4
    # Count strong-beat onsets (beat 1 or beat 3 positions).
    onset: Fraction = Fraction(0)
    strong_onsets: int = 0
    for i, d in enumerate(fort_durs):
        beat_pos: Fraction = onset / beat_unit
        if beat_pos == int(beat_pos) and int(beat_pos) % 2 == 0:
            strong_onsets += 1
        onset += d

    # Need at least 2: one for cell-B boundary + one additional internal.
    # Only enforced when fortspinnung spans at least 2 beats (enough room
    # for both boundaries).  Very short fortspinnungs are exempt.
    total_fort: Fraction = sum(fort_durs)
    if total_fort >= bar_length and strong_onsets < 2:
        raise ValueError(
            "Fortspinnung too short for internal boundary requirement"
        )


# ---------------------------------------------------------------------------
# Layer 4: fill_weak_beats  (T5)
# ---------------------------------------------------------------------------

def fill_weak_beats(
    brief: ResolvedBrief,
    strong_degrees: list[int],
    rhythm_grid: dict[str, list[Fraction]],
    harmonic_slots: list[str],
    rng: random.Random,
) -> tuple[list[int], list[Fraction]]:
    """Map strong-beat anchors onto the note grid and fill gaps with passing tones."""
    # Flatten rhythm_grid into a single duration sequence.
    all_durations: list[Fraction] = []
    zone_order: list[str] = ["kopfmotiv", "fortspinnung", "kadenz", "codetta"]
    for z in zone_order:
        all_durations.extend(rhythm_grid.get(z, []))
    total_notes: int = len(all_durations)
    n_strong: int = len(strong_degrees)
    if n_strong == 0:
        return ([], list(all_durations))
    # Build onset list and find which note indices land on strong beats.
    onsets: list[Fraction] = _build_onset_list(durations=all_durations)
    strong_indices: list[int] = [
        i for i, onset in enumerate(onsets)
        if _is_strong_beat_onset(onset=onset, metre=brief.metre)
    ]
    assert len(strong_indices) == n_strong, (
        f"Grid has {len(strong_indices)} strong-beat positions but "
        f"Layer 2 produced {n_strong} degrees"
    )
    # If every note is a strong beat, no filling needed.
    if total_notes == n_strong:
        return (list(strong_degrees), list(all_durations))
    is_minor: bool = brief.mode == "minor"
    all_degrees: list[int] = [0] * total_notes
    # Place anchors.
    for k, si in enumerate(strong_indices):
        all_degrees[si] = strong_degrees[k]
    # Fill gaps between consecutive anchors (and before first / after last).
    # Build segment boundaries: each segment runs from one anchor to the next.
    boundaries: list[int] = strong_indices + [total_notes]
    # Notes before the first anchor get the first anchor's degree.
    for i in range(boundaries[0]):
        all_degrees[i] = strong_degrees[0]
    for seg in range(n_strong):
        seg_start: int = boundaries[seg]
        seg_end: int = boundaries[seg + 1]
        d_start: int = strong_degrees[seg]
        d_end: int = (
            strong_degrees[seg + 1]
            if seg + 1 < n_strong
            else strong_degrees[seg]
        )
        # Anchor is already placed; fill seg_start+1..seg_end-1.
        n_weak: int = seg_end - seg_start - 1
        if n_weak <= 0:
            continue
        weak: list[int] = _generate_weak_beats(
            d_start=d_start,
            d_end=d_end,
            n_weak=n_weak,
            is_minor=is_minor,
            zone_is_kadenz=False,
            rng=rng,
        )
        for j, w in enumerate(weak):
            all_degrees[seg_start + 1 + j] = w
    assert len(all_degrees) == total_notes, (
        f"Produced {len(all_degrees)} degrees but expected {total_notes}"
    )
    return (all_degrees, list(all_durations))


def _generate_weak_beats(
    d_start: int,
    d_end: int,
    n_weak: int,
    is_minor: bool,
    zone_is_kadenz: bool,
    rng: random.Random,
) -> list[int]:
    """Generate n_weak passing/neighbour tone degrees between d_start and d_end."""
    if n_weak == 0:
        return []

    result: list[int] = []
    diff: int = d_end - d_start

    if diff == 0:
        # Same degree: neighbour-tone pattern (step away and back).
        direction: int = rng.choice([-1, 1])
        for i in range(n_weak):
            if i % 2 == 0:
                result.append(_wrap_degree(d_start + direction))
            else:
                result.append(d_start)
    else:
        # Stepwise motion toward d_end.
        sign: int = 1 if diff > 0 else -1
        current: int = d_start
        steps_to_target: int = abs(diff)

        for i in range(n_weak):
            steps_remaining: int = n_weak - i
            dist_to_end: int = abs(_degree_distance(current, d_end))

            if dist_to_end > 0 and steps_remaining > 0:
                # Step toward d_end.
                current = _wrap_degree(current + sign)
            else:
                # Reached d_end early: add neighbour tones.
                nb_dir: int = rng.choice([-1, 1])
                current = _wrap_degree(current + nb_dir)

            result.append(current)

    # Apply natural-minor constraint (L007).
    if is_minor and not zone_is_kadenz:
        for i in range(len(result)):
            # Degrees 6 and 7 stay natural — already natural at the degree
            # level; no filtering needed since we only work with degrees 1-7.
            pass

    return result


def _degree_distance(d1: int, d2: int) -> int:
    """Signed shortest distance from d1 to d2 on the degree circle [1,7]."""
    raw: int = d2 - d1
    if raw > 3:
        return raw - 7
    if raw < -3:
        return raw + 7
    return raw


# ---------------------------------------------------------------------------
# Relaxation protocol (T6)
# ---------------------------------------------------------------------------

def apply_relaxation(
    brief: ResolvedBrief,
    step: int,
) -> ResolvedBrief:
    """Apply relaxation step and return a modified ResolvedBrief."""
    if step >= MAX_RELAXATION_STEPS:
        raise RuntimeError(
            f"Relaxation step {step} >= MAX_RELAXATION_STEPS "
            f"({MAX_RELAXATION_STEPS}); all relaxation options exhausted"
        )
    if step == 0:
        assert brief.harmonic_rhythm in HARMONIC_RHYTHM_ORDER, (
            f"Unknown harmonic_rhythm {brief.harmonic_rhythm!r}; "
            f"expected one of {HARMONIC_RHYTHM_ORDER}"
        )
        idx: int = HARMONIC_RHYTHM_ORDER.index(brief.harmonic_rhythm)
        if idx >= len(HARMONIC_RHYTHM_ORDER) - 1:
            # Already at coarsest; fall through to step 1.
            return apply_relaxation(brief=brief, step=1)
        new_hr: str = HARMONIC_RHYTHM_ORDER[idx + 1]
        return replace(brief, harmonic_rhythm=new_hr)
    if step == 1:
        new_max: int = brief.subject_length_bars[1] + 1
        return replace(
            brief,
            subject_length_bars=(brief.subject_length_bars[0], new_max),
        )
    # step == 2: increase stretto_offset by one beat.
    beat_unit: Fraction = Fraction(1, brief.metre[1])
    new_offset: Fraction = brief.stretto_offset + beat_unit
    return replace(
        brief,
        stretto_offset=new_offset,
        kopfmotiv_length=new_offset,
    )


# ---------------------------------------------------------------------------
# Stubs: not in T6 scope (T7)
# ---------------------------------------------------------------------------


def generate(
    brief: ResolvedBrief,
) -> GeneratedSubjectPair:
    """Run the five-layer model and return a GeneratedSubjectPair."""
    rng: random.Random = random.Random(brief.seed)
    current_brief: ResolvedBrief = brief

    degrees: list[int] = []
    durations: list[Fraction] = []
    harmonic_slots: list[str] = []
    length_bars: int = 0
    zones: SubjectZones = SubjectZones(
        kopfmotiv_end=0,
        fortspinnung_end=0,
        kadenz_end=0,
        codetta_end=None,
    )

    # Relaxation loop (L011: guarded).
    success: bool = False
    for relaxation_step in range(MAX_RELAXATION_STEPS + 1):
        n_rhythm_fail: int = 0
        n_inversion_fail: int = 0
        n_stretto_fail: int = 0
        n_leap_cross: int = 0
        print(
            f"\n=== Relaxation level {relaxation_step} ==="
            f"\n  harmonic_rhythm={current_brief.harmonic_rhythm}"
            f"  subject_length_bars={current_brief.subject_length_bars}"
            f"  stretto={current_brief.stretto}"
            f"  stretto_offset={current_brief.stretto_offset}"
            f"  kopfmotiv_length={current_brief.kopfmotiv_length}"
            f"  inversion_distances={current_brief.inversion_distances}"
            f"  mode={current_brief.mode}"
        )
        for _attempt in range(MAX_LAYER2_RETRIES):
            # Layer 0: choose length.
            length_bars = rng.randint(
                current_brief.subject_length_bars[0],
                current_brief.subject_length_bars[1],
            )
            # Layer 1: harmonic skeleton.
            harmonic_slots = build_harmonic_skeleton(
                brief=current_brief,
                length_bars=length_bars,
                rng=rng,
            )
            # Zone onset ranges (whole-note units).
            bl: Fraction = _bar_length(metre=current_brief.metre)
            total_dur: Fraction = bl * length_bars
            kopf_end_t: Fraction = current_brief.kopfmotiv_length
            kadenz_start_t: Fraction = total_dur - bl
            fort_start_t: Fraction = kopf_end_t
            fort_end_t: Fraction = max(kopf_end_t, kadenz_start_t)
            # Layer 2: strong-beat degrees per zone (metrical resolution).
            kopf_degrees: list[int]
            if current_brief.stretto == "required":
                kopf_degrees = kopfmotiv_from_template(
                    brief=current_brief,
                    opening_degree=current_brief.opening_degree,
                    rng=rng,
                )
            else:
                kopf_degrees = select_strong_beat_degrees(
                    brief=current_brief,
                    harmonic_slots=harmonic_slots,
                    zone_onset=Fraction(0),
                    zone_end=kopf_end_t,
                    zone="kopfmotiv",
                    rng=rng,
                )
            fort_degrees: list[int] = select_strong_beat_degrees(
                brief=current_brief,
                harmonic_slots=harmonic_slots,
                zone_onset=fort_start_t,
                zone_end=fort_end_t,
                zone="fortspinnung",
                rng=rng,
            ) if fort_end_t > fort_start_t else []
            kadenz_degrees: list[int] = select_strong_beat_degrees(
                brief=current_brief,
                harmonic_slots=harmonic_slots,
                zone_onset=kadenz_start_t,
                zone_end=total_dur,
                zone="kadenz",
                rng=rng,
            )
            strong_degrees: list[int] = kopf_degrees + fort_degrees + kadenz_degrees
            # Layer 3: note counts from density, not from strong-beat count.
            zone_note_counts: dict[str, int] = _zone_note_counts(
                brief=current_brief,
                length_bars=length_bars,
            )
            # When stretto=required, the template dictates kopfmotiv content
            # completely — override note count to match the template.
            if current_brief.stretto == "required":
                zone_note_counts["kopfmotiv"] = len(kopf_degrees)
            # apply_rhythmic_archetype may raise ValueError when the
            # fortspinnung boundary requirement (section 18) cannot be
            # satisfied with the current zone allocation.  Retry with
            # a new rng draw.
            try:
                rhythm_grid: dict[str, list[Fraction]] = apply_rhythmic_archetype(
                    brief=current_brief,
                    length_bars=length_bars,
                    zone_note_counts=zone_note_counts,
                    rng=rng,
                )
            except ValueError:
                n_rhythm_fail += 1
                continue
            # Compute SubjectZones as note indices from the note counts.
            kopf_note_end: int = zone_note_counts["kopfmotiv"]
            fort_note_end: int = kopf_note_end + zone_note_counts["fortspinnung"]
            kadenz_note_end: int = fort_note_end + zone_note_counts["kadenz"]
            zones = SubjectZones(
                kopfmotiv_end=kopf_note_end,
                fortspinnung_end=fort_note_end,
                kadenz_end=kadenz_note_end,
                codetta_end=None,
            )
            # Layer 4: fill weak beats.
            degrees, durations = fill_weak_beats(
                brief=current_brief,
                strong_degrees=strong_degrees,
                rhythm_grid=rhythm_grid,
                harmonic_slots=harmonic_slots,
                rng=rng,
            )
            # Layer 5: verify stretto and inversion.
            kopfmotiv_end_idx: int = len(kopf_degrees)
            ok: bool = verify_stretto_and_inversion(
                brief=current_brief,
                degrees=degrees,
                durations=durations,
                kopfmotiv_end_idx=kopfmotiv_end_idx,
                harmonic_slots=harmonic_slots,
            )
            # Check for leap crossings (detect_answer_type would raise).
            # Random-draw issue, not systematic; retry without advancing.
            if ok and _has_leap_crossing(degrees=degrees):
                n_leap_cross += 1
                continue
            if not ok:
                # Determine which check failed for diagnostics.
                diag_safe: frozenset[int] = _combined_safe_intervals(
                    distances=current_brief.inversion_distances,
                )
                diag_bl: Fraction = _bar_length(metre=current_brief.metre)
                diag_spb: int = _slots_per_bar(
                    harmonic_rhythm=current_brief.harmonic_rhythm,
                    metre=current_brief.metre,
                )
                onset_chk: Fraction = Fraction(0)
                inv_ok: bool = True
                for deg_chk, dur_chk in zip(degrees, durations):
                    if _is_strong_beat_onset(onset=onset_chk, metre=current_brief.metre):
                        diag_slot: int = min(
                            int(onset_chk / diag_bl * diag_spb),
                            len(harmonic_slots) - 1,
                        )
                        diag_ct: frozenset[int] = CHORD_TONES[harmonic_slots[diag_slot]]
                        if not _has_consonant_pair(
                            degree=deg_chk,
                            chord_tones=diag_ct,
                            safe_set=diag_safe,
                        ):
                            inv_ok = False
                            break
                    onset_chk += dur_chk
                if not inv_ok:
                    n_inversion_fail += 1
                else:
                    n_stretto_fail += 1
            if ok:
                success = True
                break
        if success:
            break
        print(
            f"  Level {relaxation_step} exhausted: "
            f"rhythm_fail={n_rhythm_fail} "
            f"inversion_fail={n_inversion_fail} "
            f"stretto_fail={n_stretto_fail} "
            f"leap_cross={n_leap_cross}"
        )
        # All MAX_LAYER2_RETRIES attempts failed at this level.
        if relaxation_step < MAX_RELAXATION_STEPS:
            current_brief = apply_relaxation(
                brief=current_brief,
                step=relaxation_step,
            )
    if not success:
        raise RuntimeError(
            f"generate: all {MAX_RELAXATION_STEPS} relaxation steps "
            f"exhausted ({MAX_LAYER2_RETRIES} attempts each); "
            f"stretto/inversion constraints unsatisfied "
            f"for genre={brief.genre}, stretto={brief.stretto}"
        )

    # Step 8: answer type.
    answer_type: str
    mutations: list[tuple[int, int]]
    answer_type, mutations = detect_answer_type(
        degrees=degrees,
        opening_degree=current_brief.opening_degree,
    )

    # Step 9: generate answer.
    answer_degrees: list[int]
    answer_durations: list[Fraction]
    answer_degrees, answer_durations = _generate_answer(
        subject_degrees=degrees,
        subject_durations=durations,
        answer_type=answer_type,
        opening_degree=current_brief.opening_degree,
        subject_modulates=current_brief.subject_modulates,
        answer_key_path=current_brief.answer_key_path,
        home_key=current_brief.home_key,
    )

    # Step 10: CS1.
    cs1_degrees: list[int]
    cs1_durations: list[Fraction]
    cs1_degrees, cs1_durations = generate_cs1(
        brief=current_brief,
        subject_degrees=degrees,
        subject_durations=durations,
        harmonic_slots=harmonic_slots,
        rng=rng,
    )

    # Step 11: CS2 (only for 3-voice).
    cs2_degrees: list[int] | None = None
    cs2_durations: list[Fraction] | None = None
    if len(current_brief.inversion_distances) == 2:
        cs2_degrees, cs2_durations = generate_cs2(
            brief=current_brief,
            subject_degrees=degrees,
            subject_durations=durations,
            cs1_degrees=cs1_degrees,
            cs1_durations=cs1_durations,
            harmonic_slots=harmonic_slots,
            rng=rng,
        )

    # Step 12-15: codetta.
    kadenz_last_degree: int = degrees[zones.kadenz_end - 1]
    answer_opening_degree: int = answer_degrees[0]
    codetta_result = generate_codetta(
        brief=current_brief,
        kadenz_last_degree=kadenz_last_degree,
        answer_opening_degree=answer_opening_degree,
        rng=rng,
    )

    # Update zones if codetta was generated.
    if codetta_result is not None:
        codetta_degrees_out: list[int]
        codetta_durations_out: list[Fraction]
        codetta_degrees_out, codetta_durations_out = codetta_result
        # Append codetta to subject sequences.
        degrees = list(degrees) + codetta_degrees_out
        durations = list(durations) + codetta_durations_out
        zones = SubjectZones(
            kopfmotiv_end=zones.kopfmotiv_end,
            fortspinnung_end=zones.fortspinnung_end,
            kadenz_end=zones.kadenz_end,
            codetta_end=len(degrees),
        )

    return GeneratedSubjectPair(
        subject_degrees=degrees,
        subject_durations=durations,
        answer_degrees=answer_degrees,
        answer_durations=answer_durations,
        answer_type=answer_type,
        cs1_degrees=cs1_degrees,
        cs1_durations=cs1_durations,
        cs2_degrees=cs2_degrees,
        cs2_durations=cs2_durations,
        zones=zones,
        home_key=current_brief.home_key,
        metre=current_brief.metre,
    )


def generate_codetta(
    brief: ResolvedBrief,
    kadenz_last_degree: int,
    answer_opening_degree: int,
    rng: random.Random,
) -> tuple[list[int], list[Fraction]] | None:
    """Generate codetta degrees and durations, or None when not needed."""
    # --- Decide whether to generate ---
    if brief.codetta == "none":
        return None

    if brief.codetta == "optional":
        # Generate only if kadenz_last_degree is NOT a chord tone of
        # the answer's opening harmony.
        answer_chord: str = (
            "I" if answer_opening_degree == 1 and brief.mode == "major"
            else "i" if answer_opening_degree == 1
            else "V"
        )
        if kadenz_last_degree in CHORD_TONES[answer_chord]:
            return None

    assert brief.codetta in ("required", "optional"), (
        f"Unknown codetta value: {brief.codetta!r}; "
        f"expected required|optional|none"
    )

    # --- Degree sequence: stepwise walk ---
    dist: int = _degree_distance(kadenz_last_degree, answer_opening_degree)
    direction: int = 1 if dist > 0 else -1 if dist < 0 else 0

    if direction == 0:
        # Already at the target; minimal codetta = just the target.
        degrees: list[int] = [answer_opening_degree]
    else:
        degrees = [kadenz_last_degree]
        current: int = kadenz_last_degree
        step_count: int = abs(dist)
        for _ in range(step_count):
            current = _wrap_degree(current + direction)
            degrees.append(current)

    # --- Duration ---
    bl: Fraction = _bar_length(metre=brief.metre)
    note_count: int = len(degrees)
    codetta_bars: int = 1 if note_count <= CODETTA_SHORT_THRESHOLD else CODETTA_MAX_BARS
    total_dur: Fraction = bl * codetta_bars
    raw_dur: Fraction = total_dur / note_count
    unit: Fraction = _nearest_valid_duration(dur=raw_dur)
    durations: list[Fraction] = [unit] * note_count

    # Fix total: adjust last note.
    dur_total: Fraction = sum(durations)
    if dur_total != total_dur:
        remainder: Fraction = total_dur - sum(durations[:-1])
        if remainder > Fraction(0) and remainder in VALID_DURATIONS:
            durations[-1] = remainder
        else:
            durations[-1] = _nearest_valid_duration(dur=remainder)

    # --- Assertions ---
    for i in range(len(degrees) - 1):
        assert abs(_degree_distance(degrees[i], degrees[i + 1])) <= 1, (
            f"Codetta step {i}->{i + 1}: {degrees[i]}->{degrees[i + 1]} "
            f"exceeds step limit"
        )

    for i, d in enumerate(durations):
        assert d in VALID_DURATIONS, (
            f"Codetta duration[{i}] = {d} not in VALID_DURATIONS"
        )

    return (degrees, durations)


def generate_cs1(
    brief: ResolvedBrief,
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    harmonic_slots: list[str],
    rng: random.Random,
) -> tuple[list[int], list[Fraction]]:
    """Generate CS1 degree and duration sequence against the subject."""
    assert len(subject_degrees) == len(subject_durations)
    assert len(brief.inversion_distances) >= 1

    safe_set: frozenset[int] = _combined_safe_intervals(
        distances=brief.inversion_distances,
    )
    total_duration: Fraction = sum(subject_durations)
    n_slots: int = len(harmonic_slots)
    slot_duration: Fraction = total_duration / n_slots

    # Build subject onset positions.
    subject_onsets: list[Fraction] = _build_onset_list(
        durations=subject_durations,
    )

    # --- CS rhythm: complementary density, slot by slot ---
    cs_durations: list[Fraction] = []
    for slot_idx in range(n_slots):
        slot_start: Fraction = slot_idx * slot_duration
        subj_durs_in_slot: list[Fraction] = [
            d for o, d in zip(subject_onsets, subject_durations)
            if slot_start <= o < slot_start + slot_duration
        ]
        subj_count: int = len(subj_durs_in_slot)
        cs_count: int = _cs_note_count(
            subj_count=subj_count,
            subject_durs_in_slot=subj_durs_in_slot,
            slot_duration=slot_duration,
        )
        slot_durs: list[Fraction] = _cs_slot_durations(
            cs_count=cs_count,
            slot_duration=slot_duration,
        )
        cs_durations.extend(slot_durs)

    # Eliminate consecutive simultaneous strong-beat attacks.
    cs_durations = _enforce_cs_interlock(
        cs_durations=cs_durations,
        subject_onsets=subject_onsets,
        metre=brief.metre,
    )

    # Fix total duration: adjust last note to compensate for snapping.
    cs_durations = _fix_cs_total_duration(
        cs_durations=cs_durations,
        target=total_duration,
    )

    for i, d in enumerate(cs_durations):
        assert d in VALID_DURATIONS, (
            f"CS1 duration[{i}] = {d} not in VALID_DURATIONS"
        )
    assert sum(cs_durations) == total_duration, (
        f"CS1 total duration {sum(cs_durations)} != subject total "
        f"{total_duration}"
    )

    # --- Strong-beat degree selection ---
    cs_onsets: list[Fraction] = _build_onset_list(durations=cs_durations)
    strong_indices: list[int] = []
    strong_degrees: list[int] = []

    for i, cs_onset in enumerate(cs_onsets):
        if not _is_strong_beat_onset(onset=cs_onset, metre=brief.metre):
            continue
        strong_indices.append(i)
        slot_idx: int = min(
            int(cs_onset / slot_duration), n_slots - 1,
        )
        chord: str = harmonic_slots[slot_idx]
        chord_tones: frozenset[int] = CHORD_TONES[chord]

        # Subject degree sounding at this position.
        subj_deg: int = _degree_sounding_at(
            position=cs_onset,
            onsets=subject_onsets,
            degrees=subject_degrees,
        )

        candidates: list[int] = [
            d for d in chord_tones
            if (subj_deg - d) % 7 in safe_set
        ]
        if not candidates:
            _logger.warning(
                "No consonant CS1 degree at onset %s; "
                "closest chord tone used",
                cs_onset,
            )
            candidates = sorted(chord_tones)

        strong_degrees.append(rng.choice(candidates))

    assert len(strong_indices) >= 1, (
        "CS1 must have at least one strong-beat position"
    )

    # --- Fill weak beats ---
    cs_degrees: list[int] = _fill_cs_degrees(
        strong_indices=strong_indices,
        strong_degrees=strong_degrees,
        total_notes=len(cs_durations),
        is_minor=(brief.mode == "minor"),
        rng=rng,
    )

    assert len(cs_degrees) == len(cs_durations), (
        f"CS1 produced {len(cs_degrees)} degrees but "
        f"{len(cs_durations)} durations"
    )
    return (cs_degrees, cs_durations)


def generate_cs2(
    brief: ResolvedBrief,
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    cs1_degrees: list[int],
    cs1_durations: list[Fraction],
    harmonic_slots: list[str],
    rng: random.Random,
) -> tuple[list[int], list[Fraction]]:
    """Generate CS2 degree and duration sequence against subject and CS1."""
    assert len(brief.inversion_distances) == 2
    assert len(cs1_degrees) == len(cs1_durations)
    assert sum(cs1_durations) == sum(subject_durations), (
        f"CS1 total duration {sum(cs1_durations)} != subject total "
        f"{sum(subject_durations)}; CS1 was not generated against this subject"
    )

    d1: int = brief.inversion_distances[0]
    d2: int = brief.inversion_distances[1]
    d3: int = d2 - d1  # implicit third distance (CS1 vs CS2)

    safe_subj_cs2: frozenset[int] = _combined_safe_intervals(distances=[d2])
    safe_cs1_cs2: frozenset[int] = _combined_safe_intervals(distances=[d3])

    total_duration: Fraction = sum(subject_durations)
    n_slots: int = len(harmonic_slots)
    slot_duration: Fraction = total_duration / n_slots

    # Build onset positions for subject and CS1.
    subject_onsets: list[Fraction] = _build_onset_list(
        durations=subject_durations,
    )
    cs1_onsets: list[Fraction] = _build_onset_list(
        durations=cs1_durations,
    )

    # --- CS2 rhythm: complementary to both subject and CS1 ---
    # Use CS1 durations as the reference for complementary density,
    # so CS2 differs from CS1 (which already differs from subject).
    cs2_durations: list[Fraction] = []
    for slot_idx in range(n_slots):
        slot_start: Fraction = slot_idx * slot_duration
        cs1_durs_in_slot: list[Fraction] = [
            d for o, d in zip(cs1_onsets, cs1_durations)
            if slot_start <= o < slot_start + slot_duration
        ]
        cs1_count: int = len(cs1_durs_in_slot)
        cs2_count: int = _cs_note_count(
            subj_count=cs1_count,
            subject_durs_in_slot=cs1_durs_in_slot,
            slot_duration=slot_duration,
        )
        slot_durs: list[Fraction] = _cs_slot_durations(
            cs_count=cs2_count,
            slot_duration=slot_duration,
        )
        cs2_durations.extend(slot_durs)

    # Interlock against both subject and CS1 onsets.
    all_other_onsets: list[Fraction] = sorted(
        set(subject_onsets) | set(cs1_onsets),
    )
    cs2_durations = _enforce_cs_interlock(
        cs_durations=cs2_durations,
        subject_onsets=all_other_onsets,
        metre=brief.metre,
    )

    cs2_durations = _fix_cs_total_duration(
        cs_durations=cs2_durations,
        target=total_duration,
    )

    for i, d in enumerate(cs2_durations):
        assert d in VALID_DURATIONS, (
            f"CS2 duration[{i}] = {d} not in VALID_DURATIONS"
        )
    assert sum(cs2_durations) == total_duration, (
        f"CS2 total duration {sum(cs2_durations)} != subject total "
        f"{total_duration}"
    )

    # --- Strong-beat degree selection (three-distance check) ---
    cs2_onsets: list[Fraction] = _build_onset_list(durations=cs2_durations)
    strong_indices: list[int] = []
    strong_degrees: list[int] = []

    for i, cs2_onset in enumerate(cs2_onsets):
        if not _is_strong_beat_onset(onset=cs2_onset, metre=brief.metre):
            continue
        strong_indices.append(i)
        slot_idx: int = min(
            int(cs2_onset / slot_duration), n_slots - 1,
        )
        chord: str = harmonic_slots[slot_idx]
        chord_tones: frozenset[int] = CHORD_TONES[chord]

        subj_deg: int = _degree_sounding_at(
            position=cs2_onset,
            onsets=subject_onsets,
            degrees=subject_degrees,
        )
        cs1_deg: int = _degree_sounding_at(
            position=cs2_onset,
            onsets=cs1_onsets,
            degrees=cs1_degrees,
        )

        # Three-distance filter: subject-CS2, CS1-CS2 must both be consonant.
        candidates: list[int] = [
            c for c in chord_tones
            if (
                (subj_deg - c) % 7 in safe_subj_cs2
                and (cs1_deg - c) % 7 in safe_cs1_cs2
            )
        ]

        if not candidates:
            # Fallback: pick chord tone with fewest distance violations.
            _logger.warning(
                "No fully consonant CS2 degree at onset %s; "
                "using least-faulty chord tone",
                cs2_onset,
            )
            candidates = _least_faulty_chord_tones(
                chord_tones=chord_tones,
                subj_deg=subj_deg,
                cs1_deg=cs1_deg,
                safe_subj_cs2=safe_subj_cs2,
                safe_cs1_cs2=safe_cs1_cs2,
            )

        strong_degrees.append(rng.choice(candidates))

    assert len(strong_indices) >= 1, (
        "CS2 must have at least one strong-beat position"
    )

    # --- Fill weak beats ---
    cs2_degrees: list[int] = _fill_cs_degrees(
        strong_indices=strong_indices,
        strong_degrees=strong_degrees,
        total_notes=len(cs2_durations),
        is_minor=(brief.mode == "minor"),
        rng=rng,
    )

    assert len(cs2_degrees) == len(cs2_durations), (
        f"CS2 produced {len(cs2_degrees)} degrees but "
        f"{len(cs2_durations)} durations"
    )
    return (cs2_degrees, cs2_durations)


# ---------------------------------------------------------------------------
# Kopfmotiv templates (T6)
# ---------------------------------------------------------------------------


def kopfmotiv_from_template(
    brief: ResolvedBrief,
    opening_degree: int,
    rng: random.Random,
) -> list[int]:
    """Generate a Kopfmotiv degree sequence from pre-verified interval templates."""
    assert brief.stretto == "required", (
        f"kopfmotiv_from_template only for stretto=required, got {brief.stretto!r}"
    )
    note_count: int = int(brief.kopfmotiv_length / KOPFMOTIV_BASE_UNIT)
    assert note_count >= 2, (
        f"Kopfmotiv too short for template: "
        f"{brief.kopfmotiv_length} yields {note_count} notes"
    )
    semitone_table: dict[int, int] = (
        MAJOR_SEMITONES if brief.mode == "major" else MINOR_SEMITONES
    )
    tonic_chord: str = "I" if brief.mode == "major" else "i"
    valid_closing: frozenset[int] = CHORD_TONES[tonic_chord] | CHORD_TONES["V"]
    all_moves: list[int] = []
    for m in SAFE_STEP_INTERVALS + SAFE_LEAP_INTERVALS:
        all_moves.append(m)
        all_moves.append(-m)
    opening_st: int = semitone_table[opening_degree]
    for _ in range(MAX_LAYER2_RETRIES):
        degrees: list[int] = [opening_degree]
        has_direction_change: bool = False
        prev_direction: int = 0
        walk_valid: bool = True
        for _step in range(note_count - 1):
            move: int = rng.choice(all_moves)
            new_deg: int = _wrap_degree(degrees[-1] + move)
            new_st: int = semitone_table[new_deg]
            if abs(new_st - opening_st) > KOPFMOTIV_SPAN_FUGUE:
                walk_valid = False
                break
            degrees.append(new_deg)
            direction: int = 1 if move > 0 else -1
            if prev_direction != 0 and direction != prev_direction:
                has_direction_change = True
            prev_direction = direction
        if not walk_valid:
            continue
        if not has_direction_change:
            continue
        if degrees[-1] not in valid_closing:
            continue
        return degrees
    raise ValueError(
        f"kopfmotiv_from_template: exhausted {MAX_LAYER2_RETRIES} attempts; "
        f"opening_degree={opening_degree}, "
        f"kopfmotiv_length={brief.kopfmotiv_length}"
    )


# ---------------------------------------------------------------------------
# Layer 5: verify_stretto_and_inversion (T6)
# ---------------------------------------------------------------------------


def verify_stretto_and_inversion(
    brief: ResolvedBrief,
    degrees: list[int],
    durations: list[Fraction],
    kopfmotiv_end_idx: int,
    harmonic_slots: list[str] | None = None,
) -> bool:
    """Verify inversion consonance and stretto validity for the subject."""
    # --- Check A: inversion consonance at all strong beats ---
    safe_set: frozenset[int] = _combined_safe_intervals(
        distances=brief.inversion_distances,
    )
    bl: Fraction = _bar_length(metre=brief.metre)
    spb: int = _slots_per_bar(
        harmonic_rhythm=brief.harmonic_rhythm,
        metre=brief.metre,
    )
    onset: Fraction = Fraction(0)
    for deg, dur in zip(degrees, durations):
        if _is_strong_beat_onset(onset=onset, metre=brief.metre):
            # Look up chord at this onset from harmonic_slots.
            if harmonic_slots is not None:
                slot_idx: int = min(
                    int(onset / bl * spb),
                    len(harmonic_slots) - 1,
                )
                chord_tones: frozenset[int] = CHORD_TONES[harmonic_slots[slot_idx]]
                if not _has_consonant_pair(
                    degree=deg,
                    chord_tones=chord_tones,
                    safe_set=safe_set,
                ):
                    return False
            else:
                if not _is_consonant_at_all_distances(
                    degree=deg,
                    distances=brief.inversion_distances,
                ):
                    return False
        onset += dur
    # --- Check B: stretto (only when required or expected) ---
    if brief.stretto not in ("required", "expected"):
        return True
    midi: tuple[int, ...] = tuple(
        _degree_to_midi(degree=d, mode=brief.mode) for d in degrees
    )
    dur_slots: tuple[int, ...] = tuple(
        _duration_to_slots(dur=d) for d in durations
    )
    offset_slots: int = _duration_to_slots(dur=brief.stretto_offset)
    assert offset_slots > 0, (
        f"stretto_offset must produce positive slots, got {brief.stretto_offset}"
    )
    total_slots_count: int = sum(dur_slots)
    if offset_slots >= total_slots_count:
        return False
    # Subject vs subject.
    subj_result = _evaluate_stretto_offset(
        midi=midi,
        dur_slots=dur_slots,
        offset_slots=offset_slots,
        metre=brief.metre,
    )
    if not subj_result.viable:
        return False
    # Subject vs tonal answer (when answer is tonal).
    answer_type, _ = detect_answer_type(
        degrees=degrees,
        opening_degree=brief.opening_degree,
    )
    if answer_type == "tonal":
        answer_degrees, answer_durations = _generate_answer(
            subject_degrees=degrees,
            subject_durations=durations,
            answer_type=answer_type,
            opening_degree=brief.opening_degree,
            subject_modulates=brief.subject_modulates,
            answer_key_path=brief.answer_key_path,
            home_key=brief.home_key,
        )
        answer_midi: tuple[int, ...] = tuple(
            _degree_to_midi(degree=d, mode=brief.mode)
            for d in answer_degrees
        )
        ans_result = _evaluate_stretto_offset(
            midi=midi,
            dur_slots=dur_slots,
            offset_slots=offset_slots,
            metre=brief.metre,
            follower_midi=answer_midi,
        )
        if not ans_result.viable:
            return False
    return True
