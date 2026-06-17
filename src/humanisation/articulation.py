"""Articulation model: shorten (or, for sustained notes, lengthen) each
note's sounding duration for expressive detachment.

Every note starts from the profile's default gate, then context nudges
it: phrase endings breathe, fast notes crisp up, leaps detach slightly,
and peaks / resolutions are allowed to sing a little longer. The result
multiplies the note's duration. Durations are quantised to the tick grid.
"""
from dataclasses import replace

from common.constants import (
    HUMANISATION_FAST_NOTE_WHOLE,
    HUMANISATION_LEAP_GATE,
    HUMANISATION_MIN_DURATION_WHOLE,
    HUMANISATION_PEAK_MIN_GATE,
    HUMANISATION_RESOLUTION_MIN_GATE,
    HUMANISATION_TICKS_PER_WHOLE,
)
from humanisation.analysis import NoteContext, PerfNote
from humanisation.profile import ArticulationProfile, HumanisationProfile


def _duration_factor(note: PerfNote, ctx: NoteContext,
                     profile: ArticulationProfile) -> float:
    factor: float = profile.default_gate
    if ctx.phrase.is_phrase_boundary:
        factor *= profile.phrase_end_gate
    if note.duration < HUMANISATION_FAST_NOTE_WHOLE:
        factor = min(factor, profile.fast_passage_gate)
    if ctx.melodic.is_leap:
        factor *= HUMANISATION_LEAP_GATE
    if ctx.melodic.is_peak:
        factor = max(factor, HUMANISATION_PEAK_MIN_GATE)
    if ctx.harmonic.is_resolution:
        factor = max(factor, HUMANISATION_RESOLUTION_MIN_GATE)
    return factor


def apply_articulation(notes: list[PerfNote], contexts: list[NoteContext],
                       profile: HumanisationProfile) -> list[PerfNote]:
    articulation: ArticulationProfile = profile.articulation
    result: list[PerfNote] = []
    for note, ctx in zip(notes, contexts):
        scaled: float = note.duration * _duration_factor(note, ctx, articulation)
        ticks: int = max(1, round(scaled * HUMANISATION_TICKS_PER_WHOLE))
        duration: float = max(
            HUMANISATION_MIN_DURATION_WHOLE, ticks / HUMANISATION_TICKS_PER_WHOLE)
        result.append(replace(note, duration=duration))
    return result
