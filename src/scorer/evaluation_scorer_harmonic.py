"""Harmonic-interval quality by metric position for the evaluation scorer.

Split out of evaluation_scorer for M008; the public scorer re-imports
_harmonic_quality so the module path is unchanged for callers. The nested
`sounding` closure of the original is promoted here to a module-level helper
(_sounding_note) -- it closed over no caller locals -- which keeps
_harmonic_quality itself under the per-function cap without touching the
accumulation order that fixes its float result.

The interval between two voices is read between their LINE notes
(`theory.voice_line.voice_lines`, the line rule, L017): one defined pitch per
voice per instant. A member struck with a line note (a grip tone, a legacy
chord member) is not that voice's pitch here -- without the line rule the
reading took whichever co-onset member the voice's list happened to hold first.
"""

from fractions import Fraction

from common.constants import (
    HARMONIC_QUALITY_BY_CLASS,
    HARMONIC_STRONG_BEAT_WEIGHT,
)
from common.domain import Note
from theory.metre import is_strong_beat_onset
from theory.voice_line import voice_lines


def _sounding_note(vnotes: list[Note], t: Fraction) -> Note | None:
    for n in vnotes:
        if n.onset <= t < n.onset + n.duration:
            return n
        if n.onset > t:
            return None
    return None


def _harmonic_quality(notes: list[Note], metre: tuple[int, int]) -> float:
    by_voice: dict[int, list[Note]] = voice_lines(notes=notes)  # each voice's line, onset-sorted
    voices: list[int] = sorted(by_voice)
    if len(voices) < 2:
        return 1.0

    total_weight: float = 0.0
    total_quality: float = 0.0
    attacks: list[Fraction] = sorted({n.onset for n in notes})
    for t in attacks:
        for i, va in enumerate(voices):
            for vb in voices[i + 1:]:
                na: Note | None = _sounding_note(by_voice[va], t)
                nb: Note | None = _sounding_note(by_voice[vb], t)
                if na is None or nb is None:
                    continue
                iv: int = abs(na.pitch - nb.pitch) % 12
                quality: float = HARMONIC_QUALITY_BY_CLASS.get(iv, 0.0)
                weight: float = (
                    HARMONIC_STRONG_BEAT_WEIGHT
                    if is_strong_beat_onset(onset=t, metre=metre)
                    else 1.0
                )
                total_weight += weight
                total_quality += weight * quality
    return total_quality / total_weight if total_weight > 0 else 1.0
