"""Harmonic analysis: vertical dissonance tension per simultaneity, plus the
resolution and prepared-dissonance flags derived from each voice's recent
history.

Notes sounding at the same onset form a slice; the worst interval a note
makes against the others in its slice sets its tension.
"""
from humanisation.analysis_context_types import HarmonicContext, PerfNote

from common.constants import (
    HUMANISATION_INTERVAL_TENSION,
    HUMANISATION_PREPARATION_WINDOW_WHOLE,
    HUMANISATION_TENSION_AUDIBLE,
    HUMANISATION_TENSION_DISSONANT,
    HUMANISATION_UNKNOWN_INTERVAL_TENSION,
)


# ---------------------------------------------------------------------------
# Harmonic analysis (vertical)
# ---------------------------------------------------------------------------


def _slice_tension(slice_notes: list[PerfNote]) -> dict[int, tuple[float, int]]:
    if len(slice_notes) < 2:
        return {n.index: (0.0, 0) for n in slice_notes}
    ordered: list[PerfNote] = sorted(slice_notes, key=lambda n: n.voice)
    result: dict[int, tuple[float, int]] = {}
    for i, note in enumerate(ordered):
        max_tension: float = 0.0
        worst_interval: int = 0
        for j, other in enumerate(ordered):
            if i == j:
                continue
            interval: int = abs(note.pitch - other.pitch) % 12
            tension: float = HUMANISATION_INTERVAL_TENSION.get(
                interval, HUMANISATION_UNKNOWN_INTERVAL_TENSION)
            if tension > max_tension:
                max_tension = tension
                worst_interval = interval
        result[note.index] = (max_tension, worst_interval)
    return result


def _is_resolution(note: PerfNote, tension: float, notes: list[PerfNote],
                   tensions: dict[int, float]) -> bool:
    if tension > HUMANISATION_TENSION_AUDIBLE:
        return False
    prev: PerfNote | None = None
    for other in notes:
        if other.voice != note.voice or other.onset >= note.onset:
            continue
        if prev is None or other.onset > prev.onset:
            prev = other
    if prev is None:
        return False
    return tensions.get(prev.index, 0.0) > HUMANISATION_TENSION_DISSONANT


def _is_prepared(note: PerfNote, tension: float,
                 notes: list[PerfNote]) -> bool:
    if tension < HUMANISATION_TENSION_DISSONANT:
        return False
    for other in notes:
        crosses_voice: bool = other.voice != note.voice
        in_window: bool = (
            other.onset < note.onset
            and note.onset - other.onset < HUMANISATION_PREPARATION_WINDOW_WHOLE
        )
        if crosses_voice and in_window and other.pitch % 12 == note.pitch % 12:
            return True
    return False


def analyze_harmonic(notes: list[PerfNote]) -> list[HarmonicContext]:
    slices: dict[int, list[PerfNote]] = {}
    for n in notes:
        key: int = round(n.onset * 1_000_000)
        slices.setdefault(key, []).append(n)

    tensions: dict[int, float] = {}
    intervals: dict[int, int] = {}
    for slice_notes in slices.values():
        for idx, (tension, interval) in _slice_tension(slice_notes).items():
            tensions[idx] = tension
            intervals[idx] = interval

    contexts: list[HarmonicContext] = []
    for n in notes:
        tension: float = tensions.get(n.index, 0.0)
        contexts.append(HarmonicContext(
            tension=tension,
            is_resolution=_is_resolution(n, tension, notes, tensions),
            is_prepared_dissonance=_is_prepared(n, tension, notes),
            interval_class=intervals.get(n.index, 0),
        ))
    return contexts
