import logging

from common.domain import (
    GeneratedSubjectPair,
    ResolvedBrief,
    SubjectScore,
)
from theory.sg_constants import tunable_floats

# Public scoring surface. The oversized scorers and their private helpers were
# split into cohesive sibling modules for M008 (module<=80 / function<=30); the
# names are re-exported here so every external caller resolves unchanged.
from subject_generator.subject_scorer_stretto import (
    score_cell_sequenceability,
    score_stretto_viability,
)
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
    "score_stretto_viability",
]


_logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Weight vectors load from data/rules/sg_tunables.yaml (A001).
FUGUE_WEIGHTS: tuple[float, ...] = tunable_floats(name="fugue_weights", count=6)
# Priority: stretto_viability, inversion_consonance, tonal_answer_compat,
#           cell_independence, melodic_quality, cell_sequenceability

INVENTION_WEIGHTS: tuple[float, ...] = tunable_floats(
    name="invention_weights", count=6,
)
# Priority: cell_sequenceability, inversion_consonance, harmonic_clarity,
#           cell_independence, melodic_quality, stretto_viability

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

    sv: float = score_stretto_viability(pair=pair, brief=brief)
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
        components: tuple[float, ...] = (sv, ic, ta, ci, mq, cs)
    else:
        weights = INVENTION_WEIGHTS
        components = (cs, ic, ta, ci, mq, sv)

    overall: float = sum(
        w * c for w, c in zip(weights, components)
    )

    return SubjectScore(
        stretto_viability=sv,
        inversion_consonance=ic,
        tonal_answer_compat=ta,
        cell_independence=ci,
        melodic_quality=mq,
        cell_sequenceability=cs,
        overall=overall,
        genre_type=genre_type,
    )
