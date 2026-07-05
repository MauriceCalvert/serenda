"""Evaluation scorer -- per-piece dashboard, not a gate (ruling 7).

Nothing fails on a score; the scorer exists so tuning shows its
effects batch-wide. Emitted into the .trace by the driver. Tension-arc
conformance joins in v1.1 (needs per-bar arc targets at render time);
Temperley expectation modelling is post-v1.

The scoring helpers live in sibling modules (evaluation_scorer_smoothness,
evaluation_scorer_harmonic, evaluation_scorer_key) for M008; they are
re-imported here so PieceScores and score_piece stay importable from this
module path.
"""

import logging
from dataclasses import dataclass

from common.domain import Note
from scorer.evaluation_scorer_harmonic import _harmonic_quality
from scorer.evaluation_scorer_key import _key_correlation
from scorer.evaluation_scorer_smoothness import (
    _mean_interval,
    _smoothness,
    _smoothness_by_voice,
)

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
