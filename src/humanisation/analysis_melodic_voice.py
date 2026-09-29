"""Melodic and voice analysis.

Melodic analysis walks each voice in onset order to derive the interval from
the previous note, leap and peak/trough flags, and contour direction. Voice
analysis marks the melody part (resolved by the caller on the piece's formation
from the style's `melody:` selector), carries the caller-resolved thematic flag,
and scores each voice's activity relative to the busiest voice.
"""
from humanisation.analysis_context_types import (
    MelodicContext,
    PerfNote,
    VoiceContext,
)

from common.constants import HUMANISATION_STEP_SEMITONES


# ---------------------------------------------------------------------------
# Melodic analysis (per voice)
# ---------------------------------------------------------------------------


def analyze_melodic(notes: list[PerfNote]) -> list[MelodicContext]:
    by_voice: dict[int, list[PerfNote]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    for voice_notes in by_voice.values():
        voice_notes.sort(key=lambda n: n.onset)

    contexts: dict[int, MelodicContext] = {}
    for voice_notes in by_voice.values():
        for i, note in enumerate(voice_notes):
            prev: PerfNote | None = voice_notes[i - 1] if i > 0 else None
            nxt: PerfNote | None = (
                voice_notes[i + 1] if i + 1 < len(voice_notes) else None
            )
            interval: int = (note.pitch - prev.pitch) if prev else 0
            is_peak: bool = False
            is_trough: bool = False
            if prev is not None and nxt is not None:
                is_peak = note.pitch > prev.pitch and note.pitch > nxt.pitch
                is_trough = note.pitch < prev.pitch and note.pitch < nxt.pitch
            elif prev is not None:
                is_peak = note.pitch > prev.pitch
                is_trough = note.pitch < prev.pitch
            direction: int = (interval > 0) - (interval < 0)
            contexts[note.index] = MelodicContext(
                interval_from_previous=interval,
                is_leap=abs(interval) > HUMANISATION_STEP_SEMITONES,
                is_peak=is_peak,
                is_trough=is_trough,
                contour_direction=direction,
            )
    return [contexts[n.index] for n in notes]


# ---------------------------------------------------------------------------
# Voice analysis
# ---------------------------------------------------------------------------


def analyze_voice(notes: list[PerfNote], melody: int) -> list[VoiceContext]:
    counts: dict[int, int] = {}
    for n in notes:
        counts[n.voice] = counts.get(n.voice, 0) + 1
    busiest: int = max(counts.values()) if counts else 1
    return [
        VoiceContext(
            is_melody=n.voice == melody,
            is_thematic=n.is_thematic,
            activity_ratio=counts.get(n.voice, 0) / busiest,
            voice_id=n.voice,
        )
        for n in notes
    ]
