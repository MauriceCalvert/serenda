"""Interval, consonance, and diatonic-degree helpers."""

from fractions import Fraction

from subject_generator.sg_constants import (
    CONSONANT_INTERVAL_CLASSES,
    MAJOR_SEMITONES,
    MINOR_SEMITONES,
)


def compute_variable_intervals(distances: list[int]) -> frozenset[int]:
    """Return intervals that are consonant in the original but dissonant after inversion.

    Variable intervals (Taneyev §6.5) are diatonic interval classes m (mod 7)
    where m is consonant but (dist - m) % 7 is dissonant, or vice versa.
    Uses the same derivative formula as safe_intervals_for_distance.
    """
    variable: set[int] = set()
    for d in distances:
        for m in range(7):
            derivative: int = (d - m) % 7
            m_consonant: bool = m in CONSONANT_INTERVAL_CLASSES
            d_consonant: bool = derivative in CONSONANT_INTERVAL_CLASSES
            if m_consonant != d_consonant:
                variable.add(m)
    return frozenset(variable)


def safe_intervals_for_distance(dist: int) -> frozenset[int]:
    """Return interval classes (mod 7) that are safe at *dist*."""
    safe: set[int] = set()
    for i in range(7):
        inv: int = (dist - i) % 7
        if i in CONSONANT_INTERVAL_CLASSES and inv in CONSONANT_INTERVAL_CLASSES:
            safe.add(i)
    return frozenset(safe)


def combined_safe_intervals(distances: list[int]) -> frozenset[int]:
    """Intersection of safe-interval sets across all inversion distances."""
    if not distances:
        return CONSONANT_INTERVAL_CLASSES
    result: frozenset[int] = safe_intervals_for_distance(dist=distances[0])
    for d in distances[1:]:
        result &= safe_intervals_for_distance(dist=d)
        if not result:
            break
    return result


def has_consonant_pair(
    degree: int,
    chord_tones: frozenset[int],
    safe_set: frozenset[int],
) -> bool:
    """True if *degree* can form a safe interval with some chord tone."""
    for other in chord_tones:
        if (degree - other) % 7 in safe_set:
            return True
    return False


def semitones(degree: int, mode: str) -> int:
    """Semitone offset from tonic for a diatonic degree."""
    table: dict[int, int] = MAJOR_SEMITONES if mode == "major" else MINOR_SEMITONES
    return table[degree]


def wrap_degree(d: int) -> int:
    """Wrap a raw degree value into [1, 7]."""
    return ((d - 1) % 7) + 1


def degree_distance(d1: int, d2: int) -> int:
    """Signed shortest distance from d1 to d2 on the degree circle [1, 7]."""
    raw: int = d2 - d1
    if raw > 3:
        return raw - 7
    if raw < -3:
        return raw + 7
    return raw


def compute_pitch_levels(
    degrees: list[int] | tuple[int, ...],
) -> list[int]:
    """Cumulative diatonic pitch level from a degree sequence. pl[0] = 0."""
    pls: list[int] = [0]
    for d1, d2 in zip(degrees, degrees[1:]):
        pls.append(pls[-1] + degree_distance(d1=d1, d2=d2))
    return pls


def is_consonant_at_all_distances(degree: int, distances: list[int]) -> bool:
    """True if degree is consonant at every inversion distance simultaneously."""
    safe: frozenset[int] = combined_safe_intervals(distances=distances)
    return ((degree - 1) % 7) in safe


KEY_PC: dict[str, int] = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7,
    "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11,
}

MAJOR_SCALE_ST: tuple[int, ...] = (0, 2, 4, 5, 7, 9, 11)
MINOR_SCALE_ST: tuple[int, ...] = (0, 2, 3, 5, 7, 8, 10)


def parse_key(key: str) -> tuple[int, str]:
    """Return (root_pitch_class, mode) from a serenda key string."""
    if key.endswith("m") and len(key) > 1:
        root, mode = key[:-1], "minor"
    else:
        root, mode = key, "major"
    assert root in KEY_PC, f"Unknown key root: {root!r}"
    return KEY_PC[root], mode


def diatonic_pos_to_midi(
    pos: int,
    root_pc: int,
    scale: tuple[int, ...],
) -> int:
    """MIDI pitch for a diatonic position (0-based). Handles pc wraparound."""
    octave: int = pos // 7
    deg_idx: int = pos % 7
    pc: int = (root_pc + scale[deg_idx]) % 12
    if pc < root_pc:
        return (octave + 2) * 12 + pc
    return (octave + 1) * 12 + pc


def tie_suspensions(notes: list, metre: tuple[int, int]) -> list:
    """Merge contiguous equal-pitch pairs whose second note attacks on a
    strong beat into one held note (a suspension tie).

    Single source of truth for the suspension tie (#0037, A007): the
    solver (#0037) emits a suspension as a re-articulated equal-pitch
    repeat -- the prep struck on a weak beat, the held note re-struck on
    the strong beat. Realised as two attacks, R015 reads it as an
    unprepared dissonance (the held note ATTACKS, it does not sustain).
    Merging the pair into one sustained note is what makes
    piece_checker._dissonance_justified see a suspension (cur.onset <
    position, resolving down by step). Every realiser that can carry a
    suspension -- the statement realiser (the CS gate), the episode,
    entry, and exordium renderers -- routes through THIS function so the
    gate verdict and the rendered surface agree. A material with no
    equal-pitch strong-beat repeat (every non-suspension line) is
    returned unchanged, so the merge is byte-identical off the
    suspension path."""
    from common.domain import Note
    from subject_generator.metre import is_strong_beat_onset

    by_voice: dict[int, list] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    merged: list = []
    for _voice, vnotes in sorted(by_voice.items()):
        vnotes.sort(key=lambda n: n.onset)
        out: list = []
        for n in vnotes:
            if (
                out
                and out[-1].pitch == n.pitch
                and out[-1].onset + out[-1].duration == n.onset
                and is_strong_beat_onset(onset=n.onset, metre=metre)
            ):
                held = out[-1]
                out[-1] = Note(
                    pitch=held.pitch,
                    onset=held.onset,
                    duration=held.duration + n.duration,
                    voice=held.voice,
                    degree=held.degree,
                )
            else:
                out.append(n)
        merged.extend(out)
    merged.sort(key=lambda n: (n.onset, n.voice))
    return merged


def realise_statement_voices(
    voices: list[tuple[list[int], list[Fraction], list[int], int]],
    key: str,
    metre: tuple[int, int] = (4, 4),
):
    """Realise voices into the canonical statement alignment in *key*.

    Each voice is (degrees, durations, pitch_levels, anchor_octave); the
    realised MIDI uses the voice's OWN explicit pitch-level contour
    (octave-invariant under whole-octave anchoring, so every interval the
    D013 walk judges is preserved). All voices start at onset 0. Single
    source of truth for the pair gate (generate._pair_statement_faults)
    and the CS selection filter (countersubject) -- both feed the result
    to checker.piece_checker.check_piece, the realised-pitch authority.

    Suspension repeats are tied here (#0037) so the CS gate judges the
    same sustained surface the renderers ship; *metre* drives the strong-
    beat test (the realised voices share the pair's metre). Off the
    suspension path no equal-pitch strong-beat repeat exists, so the tie
    is byte-identical."""
    from common.domain import Note
    notes: list = []
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    for voice, (degrees, durations, pls, anchor_oct) in enumerate(voices):
        base_pos: int = anchor_oct * 7 + (degrees[0] - 1)
        onset: Fraction = Fraction(0)
        for degree, dur, pl in zip(degrees, durations, pls):
            pos: int = base_pos + pl - pls[0]
            midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
            notes.append(Note(
                pitch=midi, onset=onset, duration=dur, voice=voice, degree=degree,
            ))
            onset += dur
    return tie_suspensions(notes=notes, metre=metre)


def compute_diatonic_bounds(
    lo: int,
    hi: int,
    root_pc: int,
    mode: str,
    opening_degree: int,
    opening_octave: int,
) -> tuple[int, int]:
    """Return (pl_lo, pl_hi) such that all pitch levels in [pl_lo, pl_hi]
    produce MIDI pitches within [lo, hi].

    Walk-the-scale algorithm from pitch_realization_spec Rule 1.
    """
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    base_pos: int = opening_octave * 7 + (opening_degree - 1)
    opening_midi: int = diatonic_pos_to_midi(
        pos=base_pos, root_pc=root_pc, scale=scale,
    )
    assert lo <= opening_midi <= hi, (
        f"Opening MIDI {opening_midi} outside instrument range [{lo}, {hi}]: "
        f"degree={opening_degree}, octave={opening_octave}, root_pc={root_pc}, mode={mode}"
    )

    # Walk upward
    max_iterations: int = 200
    pl_hi: int = 0
    for _ in range(max_iterations):
        pos: int = base_pos + pl_hi + 1
        midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
        if midi > hi:
            break
        pl_hi += 1
    else:
        assert False, f"compute_diatonic_bounds: upward walk exceeded {max_iterations} iterations"

    # Walk downward
    pl_lo: int = 0
    for _ in range(max_iterations):
        pos = base_pos + pl_lo - 1
        midi = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
        if midi < lo:
            break
        pl_lo -= 1
    else:
        assert False, f"compute_diatonic_bounds: downward walk exceeded {max_iterations} iterations"

    assert pl_lo <= 0 <= pl_hi, (
        f"Impossible bounds: pl_lo={pl_lo}, pl_hi={pl_hi} "
        f"(opening should be in range)"
    )
    return (pl_lo, pl_hi)


def least_faulty_chord_tones(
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
