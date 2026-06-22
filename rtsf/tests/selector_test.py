"""Layer 3 (selector) tests, including the s10 falsifiable fixture: the cliche
pole (constant stream) and the noise pole (uniformly-random stream) must both
score BELOW a coherent-novel exemplar on the information-dynamics term."""

import random

from chromatic.cp_types import ChordRegion, Derivation, ProductionNode
from chromatic.selector import (
    information_content,
    information_dynamics,
    reducibility,
    selector_score,
)

_ALPHABET = ("T", "PD", "D")


def _cliche(n: int) -> tuple[str, ...]:
    # The #0061 constant-transposition pole: one token forever.
    return ("T",) * n


def _noise(n: int) -> tuple[str, ...]:
    # Uniformly random over the function alphabet (deterministic seed).
    rng = random.Random(20260622)
    return tuple(rng.choice(_ALPHABET) for _ in range(n))


def _coherent(n: int) -> tuple[str, ...]:
    # A learnable-novel structure: a functional cycle repeated, so the
    # predictor measurably improves across the stream.
    cycle = ("T", "PD", "D", "T")
    return tuple(cycle[i % len(cycle)] for i in range(n))


def check_information_content_is_nonnegative() -> None:
    ic = information_content(tokens=_coherent(24))
    assert len(ic) == 24
    assert all(v >= 0.0 for v in ic)


def check_cliche_scores_below_coherent() -> None:
    assert information_dynamics(tokens=_cliche(24)) < information_dynamics(
        tokens=_coherent(24)
    )


def check_noise_scores_below_coherent() -> None:
    assert information_dynamics(tokens=_noise(24)) < information_dynamics(
        tokens=_coherent(24)
    )


def check_coherent_learning_progress_is_positive() -> None:
    # The predictor learns the cycle: the second half is more predictable.
    assert information_dynamics(tokens=_coherent(24)) > 0.0


def check_reducibility_is_negative_logprob() -> None:
    tree = ProductionNode(
        symbol="T", key="C", production_id="t_tonic", children=(),
        region=ChordRegion(numeral="I", function="T", key="C", remoteness=0),
    )
    deriv = Derivation(
        tree=tree,
        regions=(ChordRegion(numeral="I", function="T", key="C", remoteness=0),),
        logprob=-2.5,
    )
    assert reducibility(derivation=deriv) == 2.5
    r, i, sel = selector_score(derivation=deriv)
    assert r == 2.5
