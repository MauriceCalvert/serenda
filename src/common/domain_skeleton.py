# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The two-voice episode skeleton: the subject-derived material an episode sequences.

Split out of `common.domain_plan` (M008: that module reached its cap when `EpisodeSpec` gained
`sequence_step`, W6 section 3.1); `common.domain_plan` and `common.domain` re-export it, so
every importer is unchanged.
"""
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class PairedSkeleton:
    """Two-voice structural skeleton for episode sequencing."""
    upper_degrees:       tuple[int, ...]
    upper_durations:     tuple[Fraction, ...]
    upper_pitch_levels:  tuple[int, ...]
    lower_degrees:       tuple[int, ...]
    lower_durations:     tuple[Fraction, ...]
    lower_pitch_levels:  tuple[int, ...]
    total_duration:      Fraction               # time span of one full statement
    source:              str                    # "kopfmotiv" | "kadenz" | "fortspinnung" | "inverted_kopfmotiv"
    lower_onset_offset:  Fraction               # temporal displacement of lower voice from upper;
