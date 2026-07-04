"""Codetta generator: stepwise bridge from kadenz to answer opening."""

import random
from fractions import Fraction

from common.domain import ResolvedBrief
from theory.sg_constants import (
    CHORD_TONES,
    CODETTA_MAX_BARS,
    CODETTA_SHORT_THRESHOLD,
    VALID_DURATIONS,
)
from theory.harmony import degree_distance, wrap_degree
from theory.metre import bar_length, nearest_valid_duration

__all__ = ["generate_codetta"]


def _build_degrees(
    *,
    kadenz_last_degree: int,
    answer_opening_degree: int,
) -> list[int]:
    """Stepwise degree walk from kadenz last degree to answer opening."""
    dist: int = degree_distance(kadenz_last_degree, answer_opening_degree)
    direction: int = 1 if dist > 0 else -1 if dist < 0 else 0

    if direction == 0:
        return [answer_opening_degree]

    degrees: list[int] = [kadenz_last_degree]
    current: int = kadenz_last_degree
    step_count: int = abs(dist)
    for _ in range(step_count):
        current = wrap_degree(current + direction)
        degrees.append(current)
    return degrees


def _build_durations(
    *,
    metre: tuple[int, int],
    note_count: int,
) -> list[Fraction]:
    """Even durations spanning the codetta span, remainder trued at the tail."""
    bl: Fraction = bar_length(metre=metre)
    codetta_bars: int = 1 if note_count <= CODETTA_SHORT_THRESHOLD else CODETTA_MAX_BARS
    total_dur: Fraction = bl * codetta_bars
    raw_dur: Fraction = total_dur / note_count
    unit: Fraction = nearest_valid_duration(dur=raw_dur)
    durations: list[Fraction] = [unit] * note_count

    dur_total: Fraction = sum(durations)
    if dur_total != total_dur:
        remainder: Fraction = total_dur - sum(durations[:-1])
        if remainder > Fraction(0) and remainder in VALID_DURATIONS:
            durations[-1] = remainder
        else:
            durations[-1] = nearest_valid_duration(dur=remainder)
    return durations


def generate_codetta(
    brief: ResolvedBrief,
    kadenz_last_degree: int,
    answer_opening_degree: int,
    rng: random.Random,
) -> tuple[list[int], list[Fraction]] | None:
    """Generate codetta degrees and durations, or None when not needed."""
    if brief.codetta == "none":
        return None

    if brief.codetta == "optional":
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
    degrees: list[int] = _build_degrees(
        kadenz_last_degree=kadenz_last_degree,
        answer_opening_degree=answer_opening_degree,
    )

    # --- Duration ---
    durations: list[Fraction] = _build_durations(
        metre=brief.metre,
        note_count=len(degrees),
    )

    # --- Assertions ---
    for i in range(len(degrees) - 1):
        assert abs(degree_distance(degrees[i], degrees[i + 1])) <= 1, (
            f"Codetta step {i}->{i + 1}: {degrees[i]}->{degrees[i + 1]} "
            f"exceeds step limit"
        )

    for i, d in enumerate(durations):
        assert d in VALID_DURATIONS, (
            f"Codetta duration[{i}] = {d} not in VALID_DURATIONS"
        )

    return (degrees, durations)
