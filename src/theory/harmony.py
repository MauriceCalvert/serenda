"""Interval, consonance, and diatonic-degree helpers.

Facade module: the implementations live in cohesive sibling modules
(harmony_intervals, harmony_degrees, harmony_scale, harmony_seat,
harmony_realise) and are re-exported here so `theory.harmony.<symbol>`
keeps resolving for every existing importer. Import from the sibling
modules for new code; this facade preserves the public API surface.
"""

from theory.harmony_degrees import (
    answer_pitch_levels,
    compute_pitch_levels,
    degree_distance,
    melodic_inversion,
    wrap_degree,
)
from theory.harmony_intervals import (
    combined_safe_intervals,
    compute_variable_intervals,
    consonant_cs_degrees,
    safe_intervals_for_distance,
    semitones,
)
from theory.harmony_realise import (
    realise_statement_voices,
    tie_suspensions,
)
from theory.harmony_scale import (
    KEY_PC,
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    degrees_to_midi_or_none,
    degrees_to_midi_with_octave,
    diatonic_pos_to_midi,
    parse_key,
)
from theory.harmony_seat import (
    compute_diatonic_bounds,
    nearest_diatonic_pos,
    line_seats_in_compass,
    max_diatonic_span_for_semitones,
)

__all__ = [
    "KEY_PC",
    "MAJOR_SCALE_ST",
    "MINOR_SCALE_ST",
    "answer_pitch_levels",
    "combined_safe_intervals",
    "compute_diatonic_bounds",
    "compute_pitch_levels",
    "compute_variable_intervals",
    "consonant_cs_degrees",
    "degree_distance",
    "diatonic_pos_to_midi",
    "line_seats_in_compass",
    "max_diatonic_span_for_semitones",
    "melodic_inversion",
    "parse_key",
    "realise_statement_voices",
    "safe_intervals_for_distance",
    "semitones",
    "tie_suspensions",
    "wrap_degree",
]
