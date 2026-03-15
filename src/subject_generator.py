import random
from fractions import Fraction

from src.domain import (
    GeneratedSubjectPair,
    ResolvedBrief,
    SubjectZones,
)


MAX_LAYER2_RETRIES:   int = 200
MAX_RELAXATION_STEPS: int = 3
KOPFMOTIV_SPAN_FUGUE: int = 5
KOPFMOTIV_SPAN_INV:   int = 9
SAFE_STEP_INTERVALS:  tuple[int, ...] = (1, 2)
SAFE_LEAP_INTERVALS:  tuple[int, ...] = (3, 4)
TONIC_MAX_RECURRENCE: int = 2


def apply_relaxation(
    brief: ResolvedBrief,
    step: int,
) -> ResolvedBrief:
    """Apply relaxation step and return a modified ResolvedBrief."""
    raise NotImplementedError


def apply_rhythmic_archetype(
    brief: ResolvedBrief,
    length_bars: int,
    zone_note_counts: dict[str, int],
    rng: random.Random,
) -> dict[str, list[Fraction]]:
    """Fill the beat grid with note durations for each zone per the rhythmic archetype."""
    raise NotImplementedError


def build_harmonic_skeleton(
    brief: ResolvedBrief,
    length_bars: int,
    rng: random.Random,
) -> list[str]:
    """Assign an implied chord to each harmonic-rhythm slot."""
    raise NotImplementedError


def compute_zone_boundaries(
    brief: ResolvedBrief,
    length_bars: int,
) -> SubjectZones:
    """Compute SubjectZones from brief.kopfmotiv_length and length_bars."""
    raise NotImplementedError


def detect_answer_type(
    degrees: list[int],
    opening_degree: int,
) -> tuple[str, list[tuple[int, int]]]:
    """Detect whether the answer is tonal or real and return the mutation list."""
    raise NotImplementedError


def fill_weak_beats(
    brief: ResolvedBrief,
    strong_degrees: list[int],
    rhythm_grid: dict[str, list[Fraction]],
    harmonic_slots: list[str],
    rng: random.Random,
) -> tuple[list[int], list[Fraction]]:
    """Insert passing and neighbour tones at weak-beat positions."""
    raise NotImplementedError


def generate(
    brief: ResolvedBrief,
) -> GeneratedSubjectPair:
    """Run the five-layer model and return a GeneratedSubjectPair."""
    raise NotImplementedError


def generate_codetta(
    brief: ResolvedBrief,
    kadenz_last_degree: int,
    answer_opening_degree: int,
    rng: random.Random,
) -> tuple[list[int], list[Fraction]] | None:
    """Generate codetta degrees and durations, or None when not needed."""
    raise NotImplementedError


def generate_cs1(
    brief: ResolvedBrief,
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    harmonic_slots: list[str],
    rng: random.Random,
) -> tuple[list[int], list[Fraction]]:
    """Generate CS1 degree and duration sequence against the subject."""
    raise NotImplementedError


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
    raise NotImplementedError


def kopfmotiv_from_template(
    brief: ResolvedBrief,
    opening_degree: int,
    rng: random.Random,
) -> list[int]:
    """Generate a Kopfmotiv degree sequence from pre-verified interval templates."""
    raise NotImplementedError


def select_strong_beat_degrees(
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    length_bars: int,
    zone: str,
    rng: random.Random,
) -> list[int]:
    """Select a consonant degree for each strong beat within the given zone."""
    raise NotImplementedError


def verify_stretto_and_inversion(
    brief: ResolvedBrief,
    degrees: list[int],
    durations: list[Fraction],
    kopfmotiv_end_idx: int,
) -> bool:
    """Verify inversion consonance and stretto validity for the subject."""
    raise NotImplementedError
