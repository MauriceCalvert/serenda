import logging

from common.domain import (
    GeneratedSubjectPair,
    ResolvedBrief,
    SubjectScore,
)

# Public scoring surface. The oversized scorers and their private helpers were
# split into cohesive sibling modules for M008 (module<=80 / function<=30); the
# names are re-exported here so every external caller resolves unchanged.
from subject_generator.subject_scorer_stretto import score_cell_sequenceability
from subject_generator.subject_scorer_harmony import (
    score_inversion_consonance,
    score_tonal_answer_compat,
)
from subject_generator.subject_scorer_cells import score_cell_independence
from subject_generator.subject_scorer_melodic import score_melodic_quality

__all__ = [
    "FUGUE_WEIGHTS",
    "INVENTION_WEIGHTS",
    "score",
    "score_cell_independence",
    "score_cell_sequenceability",
    "score_inversion_consonance",
    "score_melodic_quality",
]


_logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# DIAGNOSTIC-ONLY weight vectors. `subject_scorer.score` ranks subjects for the
# `subject_stats` report; NO composition path reads it (the pair ranking the
# pipeline uses is objective_pair_quality.score_pair_quality). These were moved
# out of sg_tunables.yaml by the knob diet 2026-07-21 -- a calibration file whose
# header promises "editing here CHANGES generator output" must not carry a knob
# that never touches generation. Edit them to re-weight the diagnostic report.
# fugue priority:     inversion_consonance, tonal_answer_compat, cell_independence,
#                     melodic_quality, cell_sequenceability
FUGUE_WEIGHTS: tuple[float, ...] = (0.25, 0.20, 0.12, 0.08, 0.05)
# invention priority: cell_sequenceability, inversion_consonance, tonal_answer_compat,
#                     cell_independence, melodic_quality
INVENTION_WEIGHTS: tuple[float, ...] = (0.30, 0.25, 0.18, 0.12, 0.10)

MIN_INDEPENDENCE_THRESHOLD: float = 0.50


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _derive_genre_type(brief: ResolvedBrief) -> str:
    """Derive genre type from brief.stretto."""
    if brief.stretto in ("required", "expected"):
        return "fugue"
    return "invention"


# ---------------------------------------------------------------------------
# Main scorer
# ---------------------------------------------------------------------------

def score(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> SubjectScore:
    """Score a GeneratedSubjectPair using per-genre weight tables."""
    genre_type: str = _derive_genre_type(brief=brief)

    ic: float = score_inversion_consonance(pair=pair, brief=brief)
    ci: float = score_cell_independence(pair=pair)
    mq: float = score_melodic_quality(pair=pair, brief=brief)
    cs: float = score_cell_sequenceability(pair=pair, brief=brief)
    ta: float = score_tonal_answer_compat(
        pair=pair,
        brief=brief,
        genre_type=genre_type,
    )

    if genre_type == "fugue":
        weights: tuple[float, ...] = FUGUE_WEIGHTS
        components: tuple[float, ...] = (ic, ta, ci, mq, cs)
    else:
        weights = INVENTION_WEIGHTS
        components = (cs, ic, ta, ci, mq)

    overall: float = sum(
        w * c for w, c in zip(weights, components)
    )

    return SubjectScore(
        inversion_consonance=ic,
        tonal_answer_compat=ta,
        cell_independence=ci,
        melodic_quality=mq,
        cell_sequenceability=cs,
        overall=overall,
        genre_type=genre_type,
    )
