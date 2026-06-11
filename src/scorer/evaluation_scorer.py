"""Evaluation scorer — per-piece dashboard, not a gate (ruling 7).

Nothing fails on a score; the scorer exists so tuning shows its
effects batch-wide. Emitted into the .trace by the driver. Tension-arc
conformance joins in v1.1 (needs per-bar arc targets at render time);
Temperley expectation modelling is post-v1.
"""

import logging
from dataclasses import dataclass
from fractions import Fraction

from common.constants import (
    HARMONIC_QUALITY_BY_CLASS,
    HARMONIC_STRONG_BEAT_WEIGHT,
    KRUMHANSL_MAJOR,
    KRUMHANSL_MINOR,
    SMOOTHNESS_STEP_SEMITONES,
)
from common.domain import Note
from subject_generator.harmony import parse_key
from subject_generator.metre import is_strong_beat_onset

_logger: logging.Logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class PieceScores:
    hard_fault_count:    int
    smoothness:          float  # fraction of melodic moves <= a step (Huron)
    smoothness_by_voice: tuple[float, ...]  # same census per voice (OD-2 target)
    mean_interval_st:    float  # mean absolute melodic interval, semitones
    harmonic_quality:    float  # consonance quality weighted by metric position
    key_correlation:     float  # Krumhansl profile correlation vs home key

    def as_dict(self) -> dict[str, float]:
        out: dict[str, float] = {
            "hard_fault_count": float(self.hard_fault_count),
            "smoothness": self.smoothness,
            "mean_interval_st": self.mean_interval_st,
            "harmonic_quality": self.harmonic_quality,
            "key_correlation": self.key_correlation,
        }
        for v, s in enumerate(self.smoothness_by_voice):
            out[f"smoothness_v{v}"] = s
        return out


def score_piece(
    notes: list[Note],
    metre: tuple[int, int],
    home_key: str,
    hard_fault_count: int,
) -> PieceScores:
    assert len(notes) > 0, "score_piece: empty note list"
    return PieceScores(
        hard_fault_count=hard_fault_count,
        smoothness=_smoothness(notes=notes),
        smoothness_by_voice=_smoothness_by_voice(notes=notes),
        mean_interval_st=_mean_interval(notes=notes),
        harmonic_quality=_harmonic_quality(notes=notes, metre=metre),
        key_correlation=_key_correlation(notes=notes, home_key=home_key),
    )


# ---------------------------------------------------------------------------
# Voice-leading smoothness (Huron pitch proximity)
# ---------------------------------------------------------------------------


def _melodic_intervals(notes: list[Note]) -> list[int]:
    by_voice: dict[int, list[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    intervals: list[int] = []
    for vnotes in by_voice.values():
        vnotes.sort(key=lambda n: n.onset)
        for a, b in zip(vnotes, vnotes[1:]):
            if a.onset + a.duration == b.onset:  # contiguous only
                intervals.append(abs(b.pitch - a.pitch))
    return intervals


def _smoothness(notes: list[Note]) -> float:
    intervals: list[int] = _melodic_intervals(notes=notes)
    if not intervals:
        return 1.0
    steps: int = sum(1 for i in intervals if i <= SMOOTHNESS_STEP_SEMITONES)
    return steps / len(intervals)


def _smoothness_by_voice(notes: list[Note]) -> tuple[float, ...]:
    """The stepwise census per voice (v1_4 OD-2: the leap-diet
    dashboard target is per voice, not pooled)."""
    voices: list[int] = sorted({n.voice for n in notes})
    return tuple(
        _smoothness(notes=[n for n in notes if n.voice == v])
        for v in voices
    )


def _mean_interval(notes: list[Note]) -> float:
    intervals: list[int] = _melodic_intervals(notes=notes)
    if not intervals:
        return 0.0
    return sum(intervals) / len(intervals)


# ---------------------------------------------------------------------------
# Harmonic-interval quality by metric position
# ---------------------------------------------------------------------------


def _harmonic_quality(notes: list[Note], metre: tuple[int, int]) -> float:
    by_voice: dict[int, list[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    for vnotes in by_voice.values():
        vnotes.sort(key=lambda n: n.onset)
    voices: list[int] = sorted(by_voice)
    if len(voices) < 2:
        return 1.0

    def sounding(vnotes: list[Note], t: Fraction) -> Note | None:
        for n in vnotes:
            if n.onset <= t < n.onset + n.duration:
                return n
            if n.onset > t:
                return None
        return None

    total_weight: float = 0.0
    total_quality: float = 0.0
    attacks: list[Fraction] = sorted({n.onset for n in notes})
    for t in attacks:
        for i, va in enumerate(voices):
            for vb in voices[i + 1:]:
                na: Note | None = sounding(by_voice[va], t)
                nb: Note | None = sounding(by_voice[vb], t)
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


# ---------------------------------------------------------------------------
# Krumhansl key-profile correlation
# ---------------------------------------------------------------------------


def _key_correlation(notes: list[Note], home_key: str) -> float:
    root_pc, mode = parse_key(key=home_key)
    profile: tuple[float, ...] = (
        KRUMHANSL_MAJOR if mode == "major" else KRUMHANSL_MINOR
    )
    weights: list[float] = [0.0] * 12
    for n in notes:
        weights[(n.pitch - root_pc) % 12] += float(n.duration)
    return _pearson(xs=weights, ys=list(profile))


def _pearson(xs: list[float], ys: list[float]) -> float:
    n: int = len(xs)
    assert n == len(ys) and n > 1
    mx: float = sum(xs) / n
    my: float = sum(ys) / n
    cov: float = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    vx: float = sum((x - mx) ** 2 for x in xs)
    vy: float = sum((y - my) ** 2 for y in ys)
    if vx == 0.0 or vy == 0.0:
        return 0.0
    return cov / (vx ** 0.5 * vy ** 0.5)
