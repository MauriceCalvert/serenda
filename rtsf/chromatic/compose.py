"""Section 7 - how the four layers compose: generate-and-select over coherent
candidates, all seeded (A005).

    plan_chromatic_panel(panel_spec, arc, seed) -> PanelResult:
        for i in range(K):                          # K seeded draws
            tree   = grammar.derive(...)            # Layer 1: coherent
            voiced = geometry.voice(tree)           # Layer 2: smooth or pruned
            if voiced is None: continue             #   (D008 - prevented)
            R, I, sel = selector.selector_score(tree)        # Layer 3
            afit      = arc.arc_cost(tree.regions, arc)      # Layer 4
            score     = sel - lambda*afit
        return argmax_score(candidates)

Each layer removes a failure mode the others cannot: the grammar makes every
candidate coherent, geometry makes it playable or prunes it, the selector
ranks interestingness, the arc ties interestingness to the planned dramaturgy.
K need not be large - the grammar's support is already concentrated on good
regions (contrast the bottom-up search, whose support was mostly garbage).
"""

import logging

from chromatic import arc as arc_layer
from chromatic import geometry, selector
from chromatic.constants import (
    ARC_FIT_WEIGHT,
    CANDIDATE_SEED_MULTIPLIER,
    CHROMATIC_CANDIDATE_DRAWS,
    SELECTOR_STASIS_WEIGHT,
    SELECTOR_VL_WEIGHT,
)
from chromatic.cp_types import (
    ChordRegion,
    Derivation,
    PanelResult,
    PanelSpec,
    PlannedArc,
    VoicedSkeleton,
)
from chromatic.grammar import derive

_logger: logging.Logger = logging.getLogger(__name__)


def _candidate_seed(seed: int, i: int) -> int:
    """Deterministic seed for candidate i (A005: arithmetic, not hash())."""
    return seed * CANDIDATE_SEED_MULTIPLIER + i


def _stasis_count(regions: tuple[ChordRegion, ...]) -> int:
    """Adjacent region pairs identical in (numeral, function, key) - each one
    renders as two verbatim bars."""
    return sum(
        1 for a, b in zip(regions, regions[1:])
        if (a.numeral, a.function, a.key) == (b.numeral, b.function, b.key)
    )


def _score_candidate(
    derivation: Derivation,
    voiced: VoicedSkeleton,
    planned: PlannedArc,
    seed: int,
) -> PanelResult:
    r_term, i_term, sel = selector.selector_score(derivation=derivation)
    afit: float = arc_layer.arc_cost(regions=derivation.regions, planned=planned)
    vl_term: float = (
        sum(voiced.vl_cost) / len(voiced.vl_cost) if voiced.vl_cost else 0.0
    )
    stasis: int = _stasis_count(regions=derivation.regions)
    score: float = (
        sel
        - ARC_FIT_WEIGHT * afit
        - SELECTOR_VL_WEIGHT * vl_term
        - SELECTOR_STASIS_WEIGHT * stasis
    )
    return PanelResult(
        skeleton=voiced, derivation=derivation, seed=seed,
        r_term=r_term, i_term=i_term, selector=sel, arc_cost=afit,
        vl_term=vl_term, stasis=stasis, score=score,
    )


def plan_chromatic_panel(
    panel_spec: PanelSpec,
    planned: PlannedArc,
    seed: int,
    draws: int = CHROMATIC_CANDIDATE_DRAWS,
) -> PanelResult:
    """Draw `draws` coherent candidates and return the highest-scoring one.

    Deterministic in (panel_spec, planned, seed): the candidate seeds are
    arithmetic and every layer below the draw is a pure function."""
    assert draws >= 1, f"draws {draws} must be >= 1"
    best: PanelResult | None = None
    pruned: int = 0
    for i in range(draws):
        cseed: int = _candidate_seed(seed=seed, i=i)
        derivation: Derivation = derive(
            home_key=panel_spec.home_key, budget=panel_spec.budget, seed=cseed,
        )
        voiced: VoicedSkeleton | None = geometry.voice(derivation=derivation)
        if voiced is None:
            pruned += 1
            continue
        candidate: PanelResult = _score_candidate(
            derivation=derivation, voiced=voiced, planned=planned, seed=cseed,
        )
        if best is None or candidate.score > best.score:
            best = candidate
    assert best is not None, (
        f"all {draws} candidates pruned by the voice-leading cap; raise "
        f"VL_DISPLACEMENT_CAP or lower the panel budget"
    )
    _logger.debug(
        "panel seed=%d: %d/%d drawn survived (%d pruned); best score=%.4f "
        "(R=%.3f I=%.3f arc=%.3f) over %d regions",
        seed, draws - pruned, draws, pruned, best.score, best.r_term,
        best.i_term, best.arc_cost, len(best.skeleton.regions),
    )
    return best
