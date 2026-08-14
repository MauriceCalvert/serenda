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
from fractions import Fraction

from common.curve import dtw_distance, normalise, resample
from common.domain import Note
from scorer.evaluation_scorer_harmonic import _harmonic_quality
from scorer.evaluation_scorer_key import _key_correlation
from scorer.evaluation_scorer_smoothness import (
    _mean_interval,
    _smoothness,
    _smoothness_by_voice,
)
from scorer.tension_measure import measure_tension
from theory.metre import bar_length

_logger: logging.Logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class PieceScores:
    hard_fault_count:    int
    smoothness:          float  # fraction of melodic moves <= a step (Huron)
    smoothness_by_voice: tuple[float, ...]  # same census per voice (OD-2 target)
    mean_interval_st:    float  # mean absolute melodic interval, semitones
    harmonic_quality:    float  # consonance quality weighted by metric position
    key_correlation:     float  # Krumhansl profile correlation vs home key
    tension_dtw:         float | None  # DTW shape distance, tension REALISED vs the arc PLANNED (#0207); None when the plan states no arc

    def as_dict(self) -> dict[str, float]:
        out: dict[str, float] = {
            "hard_fault_count": float(self.hard_fault_count),
            "smoothness": self.smoothness,
            "mean_interval_st": self.mean_interval_st,
            "harmonic_quality": self.harmonic_quality,
            "key_correlation": self.key_correlation,
        }
        # Only when an arc was planned -- an absent key reads as "no arc to conform
        # to", which the driver never hits (the arc is mandatory) but the isolation
        # scorer does. A None here would break the header's `:.4f` formatting.
        if self.tension_dtw is not None:
            out["tension_dtw"] = self.tension_dtw
        for v, s in enumerate(self.smoothness_by_voice):
            out[f"smoothness_v{v}"] = s
        return out


def _tension_conformance(
    *, notes: list[Note], metre: tuple[int, int], tension_plan: tuple[float, ...],
) -> float | None:
    """The DTW shape distance between the tension the notes REALISE and the arc the
    planner drew (#0207): the reader that makes the arc falsifiable rather than merely
    validated -- without it there is no way to tell a piece that hit its arc from one
    that ignored it. Lower is closer.

    Returns None when the plan states no arc: there is nothing to conform to, which is
    NOT the same as a perfect fit. Reads the notes for the realised curve and never the
    plan (measure_tension's own contract), then resamples the planned curve to the
    realised bar count so dtw_distance compares two same-length, peak-normalised shapes
    -- the comparator it is documented to expect."""
    if not tension_plan:
        return None
    bl: Fraction = bar_length(metre=metre)
    total_bars: int = max(int(n.onset / bl) for n in notes) + 1
    realised: tuple[float, ...] = measure_tension(
        notes=notes, bar_length=bl, total_bars=total_bars)
    planned: tuple[float, ...] = normalise(
        curve=resample(curve=tension_plan, length=total_bars))
    return dtw_distance(a=realised, b=planned)


def score_piece(
    notes: list[Note],
    metre: tuple[int, int],
    home_key: str,
    hard_fault_count: int,
    *,
    tension_plan: tuple[float, ...],
) -> PieceScores:
    assert len(notes) > 0, "score_piece: empty note list"
    return PieceScores(
        hard_fault_count=hard_fault_count,
        smoothness=_smoothness(notes=notes),
        smoothness_by_voice=_smoothness_by_voice(notes=notes),
        mean_interval_st=_mean_interval(notes=notes),
        harmonic_quality=_harmonic_quality(notes=notes, metre=metre),
        key_correlation=_key_correlation(notes=notes, home_key=home_key),
        tension_dtw=_tension_conformance(
            notes=notes, metre=metre, tension_plan=tension_plan),
    )
