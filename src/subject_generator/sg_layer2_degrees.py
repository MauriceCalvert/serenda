"""Layer 2: select strong-beat degrees and Kopfmotiv templates."""

import random
from fractions import Fraction

from src.domain import ResolvedBrief
from src.subject_generator.sg_constants import (
    CHORD_TONES,
    KOPFMOTIV_BASE_UNIT,
    KOPFMOTIV_SPAN_FUGUE,
    KOPFMOTIV_SPAN_INV,
    MAJOR_SEMITONES,
    MAX_LAYER2_RETRIES,
    MINOR_SEMITONES,
    SAFE_LEAP_INTERVALS,
    SAFE_STEP_INTERVALS,
    TONIC_MAX_RECURRENCE,
)
from src.subject_generator.sg_harmony import (
    combined_safe_intervals,
    has_consonant_pair,
)
from src.subject_generator.sg_metre import strong_beat_onsets_in_range
from src.subject_generator.sg_zones import chord_at_onset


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
    strong_onsets: list[Fraction] = strong_beat_onsets_in_range(
        start=zone_onset,
        end=zone_end,
        metre=brief.metre,
    )
    if not strong_onsets:
        return []

    safe_set: frozenset[int] = combined_safe_intervals(brief.inversion_distances)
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
        chord: str = chord_at_onset(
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
            if has_consonant_pair(degree=d, chord_tones=tones, safe_set=safe_set)
        ]

        if zone == "kopfmotiv":
            if beat_idx == 0:
                candidates = [brief.opening_degree]
            elif degrees:
                opening_st: int = semitone_table[degrees[0]]
                candidates = [
                    d for d in candidates
                    if abs(semitone_table[d] - opening_st) <= max_span
                ]

        if zone == "kadenz" and beat_idx == len(strong_onsets) - 1:
            closing_degrees: set[int] = {2, 5}
            if brief.subject_modulates:
                closing_degrees.add(1)
            candidates = [d for d in candidates if d in closing_degrees]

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
    from src.subject_generator.sg_harmony import wrap_degree

    for _ in range(MAX_LAYER2_RETRIES):
        degrees: list[int] = [opening_degree]
        has_direction_change: bool = False
        prev_direction: int = 0
        walk_valid: bool = True

        for _step in range(note_count - 1):
            move: int = rng.choice(all_moves)
            new_deg: int = wrap_degree(degrees[-1] + move)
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
