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
    "FUGUE_COMPONENTS",
    "FUGUE_WEIGHTS",
    "INVENTION_COMPONENTS",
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
# The component ORDER each weight vector is indexed by. These were prose comments; they
# are data now because the diagnostic CLI had grown its own copy of them, which drifted
# into naming a component (`harmonic_clarity`) that no field ever had, and kept a
# `stretto_viability` row for a field #0171 deleted (#0174). One source (A007).
FUGUE_COMPONENTS: tuple[str, ...] = (
    "inversion_consonance", "tonal_answer_compat", "cell_independence",
    "melodic_quality", "cell_sequenceability")
FUGUE_WEIGHTS: tuple[float, ...] = (0.25, 0.20, 0.12, 0.08, 0.05)
INVENTION_COMPONENTS: tuple[str, ...] = (
    "cell_sequenceability", "inversion_consonance", "tonal_answer_compat",
    "cell_independence", "melodic_quality")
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

    # Ordered BY NAME off the component tuple, so the weight vector and the order it is
    # indexed by can no longer drift apart (they were a tuple and a comment before).
    measured: dict[str, float] = {
        "inversion_consonance": ic, "tonal_answer_compat": ta, "cell_independence": ci,
        "melodic_quality": mq, "cell_sequenceability": cs}
    if genre_type == "fugue":
        weights: tuple[float, ...] = FUGUE_WEIGHTS
        names: tuple[str, ...] = FUGUE_COMPONENTS
    else:
        weights = INVENTION_WEIGHTS
        names = INVENTION_COMPONENTS
    assert len(names) == len(weights), (
        f"{genre_type}: {len(names)} components against {len(weights)} weights -- the "
        f"vectors must stay the same length or the zip below silently drops a term")
    components: tuple[float, ...] = tuple(measured[name] for name in names)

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


def is_rejected(*, result: SubjectScore) -> bool:
    """The spec's independence rejection: a subject with no usable SECONDARY CELL.

    `subject_scorer.md` states it outright -- a candidate is rejected when its
    `cell_independence` is at or below `MIN_INDEPENDENCE_THRESHOLD` -- and nothing read the
    constant, so the spec and the code disagreed in silence (#0199).

    IT IS A DIAGNOSTIC VERDICT, NOT A GENERATION GATE, and that is a fact about where this
    module sits rather than a softening. Nothing under `src/` imports `subject_scorer`: its
    only callers are `tools/lab/subject_runner` and `tools/subject_generator/subject_stats`,
    both of which generate subjects and then MEASURE them. So enforcing the threshold here
    cannot move a composed note, which is what the #0199 measurement (2 of 60 subjects score
    0.0) would otherwise have implied.

    `score_cell_independence` has four early `return 0.0` paths -- no secondary cell, a cell B
    under `MIN_CELL_B_DURATION`, an incomparable interval profile, and the guard below them --
    so this is reachable by construction rather than vacuous, which is what separates it from
    the two note-count floors that turned out to touch nothing.
    """
    return result.cell_independence <= MIN_INDEPENDENCE_THRESHOLD
