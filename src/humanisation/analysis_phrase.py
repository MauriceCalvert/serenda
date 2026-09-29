"""Phrase analysis: locate each note within its phrase span and measure its
position, distance to the phrase peak, and boundary role.

Callers without a FormalPlan can build uniform spans with `phrases_by_bar`;
`analyze_phrases` then derives one PhraseContext per note.
"""
from humanisation.analysis_context_types import (
    PerfNote,
    PhraseContext,
    PhraseSpan,
)

from common.constants import (
    HUMANISATION_CONSECUTIVE_EPSILON_WHOLE,
    HUMANISATION_GRID_EPSILON,
)


# ---------------------------------------------------------------------------
# Phrase helpers (callers without a plan can build spans by bar grouping)
# ---------------------------------------------------------------------------


def phrases_by_bar(
    total_whole: float,
    bar_whole: float,
    bars_per_phrase: int,
) -> list[PhraseSpan]:
    """Uniform phrase spans of `bars_per_phrase` bars across the piece, the
    last span absorbing any remainder. The final span is marked cadential.
    Used by callers (the lab, tests) that lack a FormalPlan."""
    assert bar_whole > 0.0 and bars_per_phrase >= 1 and total_whole > 0.0, (
        f"phrases_by_bar needs positive sizes: total={total_whole}, "
        f"bar={bar_whole}, bars_per_phrase={bars_per_phrase}"
    )
    step: float = bar_whole * bars_per_phrase
    spans: list[PhraseSpan] = []
    start: float = 0.0
    while start < total_whole - HUMANISATION_GRID_EPSILON:
        end: float = min(start + step, total_whole)
        spans.append(PhraseSpan(start=start, end=end, is_cadential=False))
        start = end
    if not spans:
        return [PhraseSpan(start=0.0, end=total_whole, is_cadential=True)]
    last: PhraseSpan = spans[-1]
    spans[-1] = PhraseSpan(start=last.start, end=last.end, is_cadential=True)
    return spans


def _phrase_of(onset: float, spans: list[PhraseSpan]) -> int:
    """Index of the span containing `onset`; clamps to the first/last span
    for notes that fall before or after the covered range."""
    for i, span in enumerate(spans):
        if span.start - HUMANISATION_GRID_EPSILON <= onset < span.end:
            return i
    if onset < spans[0].start:
        return 0
    return len(spans) - 1


def analyze_phrases(
    notes: list[PerfNote],
    spans: list[PhraseSpan],
    melody: int,
) -> list[PhraseContext]:
    assert spans, "analyze_phrases requires at least one phrase span"

    # Melodic peak (highest pitch of the *melody* part, resolved on the formation;
    # any-voice fallback) per phrase, and the latest onset per phrase (its boundary note).
    peak_onset: dict[int, float] = {}
    peak_pitch: dict[int, int] = {}
    last_onset: dict[int, float] = {}
    note_phrase: list[int] = [_phrase_of(n.onset, spans) for n in notes]

    for n, pid in zip(notes, note_phrase):
        prefer_melody: bool = n.voice == melody
        have: bool = pid in peak_pitch
        # Prefer a melody-voice peak; otherwise take the highest of anything.
        better: bool = (not have) or (n.pitch > peak_pitch[pid])
        if prefer_melody and better:
            peak_pitch[pid] = n.pitch
            peak_onset[pid] = n.onset
        elif (not have) and better:
            peak_pitch[pid] = n.pitch
            peak_onset[pid] = n.onset
        last_onset[pid] = max(last_onset.get(pid, n.onset), n.onset)

    contexts: list[PhraseContext] = []
    for n, pid in zip(notes, note_phrase):
        span: PhraseSpan = spans[pid]
        length: float = max(span.end - span.start, HUMANISATION_GRID_EPSILON)
        position: float = min(max((n.onset - span.start) / length, 0.0), 1.0)
        distance: float = (n.onset - peak_onset.get(pid, span.start)) / length
        is_boundary: bool = abs(n.onset - last_onset.get(pid, span.end)) < \
            HUMANISATION_CONSECUTIVE_EPSILON_WHOLE
        boundary_type: str = "none"
        if is_boundary:
            boundary_type = "cadence" if span.is_cadential else "breath"
        contexts.append(PhraseContext(
            phrase_id=pid,
            position_in_phrase=position,
            distance_to_peak=distance,
            is_phrase_boundary=is_boundary,
            boundary_type=boundary_type,
        ))
    return contexts
