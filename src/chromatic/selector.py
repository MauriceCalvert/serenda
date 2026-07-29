"""Layer 3 - the Schmidhuber objective (the selector): interestingness.

Among coherent derivations, which is beautiful? Not the most compressible
(that is the chromatic-scale cliche - minimum entropy, dead) and not the least
(noise). Beauty is COMPRESSION PROGRESS: the stimulus is compressible AND the
observer is still learning to compress it - the first derivative of the
observer's compression, not its level (s5.1, the inverted U).

Two computable terms (s5.2):
  R(tree)  - reducibility. -log P(tree) under the PCFG; a compact, probable
             tree scores low (coherent), a sprawling improbable one high.
  I(seq)   - information dynamics, after IDyOM. A variable-order Markov
             predictor reads the chord-function stream ONLINE; per-event
             information content is the surprise. Interestingness is the
             LEARNING-PROGRESS shape: the predictor measurably improves across
             the piece because of its internal structure. Both failure poles -
             cliche (nothing to learn) and noise (never learns) - have low
             learning progress; learnable-novel structure has high.

selector = -alpha*R + beta*I (s5.2), maximised. alpha, beta are typed config
(Appendix B.3), tuned by the probe loop, never by RNG (A005). The terms are
validated-but-imperfect proxies (s5.3): they reliably exclude the two poles;
they do not perfectly rank the interior, which the ear ultimately rules.
"""

import math

from chromatic.constants import (
    IDYOM_MAX_ORDER,
    IDYOM_ORDER_TRUST,
    SELECTOR_I_WEIGHT,
    SELECTOR_R_WEIGHT,
)
from chromatic.cp_types import Derivation

# A stream shorter than this carries too few events to measure a learning
# trajectory; its information-dynamics term is reported as zero (honest: the
# proxy abstains rather than reading noise as signal).
_MIN_STREAM_FOR_LEARNING: int = 4


class _OnlinePredictor:
    """A deterministic variable-order Markov predictor with back-off
    interpolation (a simplified PPM, no training - counts accrue online as the
    stream is read). prob() is queried BEFORE update(), so the information
    content measures genuine prediction and the model learns from the piece."""

    def __init__(self, max_order: int, trust: float) -> None:
        self._max_order: int = max_order
        self._trust: float = trust
        self._ctx_counts: dict[tuple[str, ...], dict[str, int]] = {}
        self._alphabet: set[str] = set()

    def prob(self, history: tuple[str, ...], token: str) -> float:
        alphabet: set[str] = self._alphabet | {token}
        size: int = max(len(alphabet), 1)
        p: float = 1.0 / size   # order -1: uniform fallback, keeps p > 0
        top: int = min(self._max_order, len(history))
        for k in range(0, top + 1):
            ctx: tuple[str, ...] = history[len(history) - k:] if k > 0 else ()
            table: dict[str, int] | None = self._ctx_counts.get(ctx)
            if not table:
                continue
            total: int = sum(table.values())
            pk: float = table.get(token, 0) / total
            # Trust the context more as it is seen more (and more for higher
            # orders); blend it over the running lower-order estimate.
            confidence: float = total / (total + size)
            lam: float = self._trust * confidence
            p = lam * pk + (1.0 - lam) * p
        return p

    def update(self, history: tuple[str, ...], token: str) -> None:
        self._alphabet.add(token)
        top: int = min(self._max_order, len(history))
        for k in range(0, top + 1):
            ctx: tuple[str, ...] = history[len(history) - k:] if k > 0 else ()
            self._ctx_counts.setdefault(ctx, {})
            self._ctx_counts[ctx][token] = self._ctx_counts[ctx].get(token, 0) + 1


def information_content(tokens: tuple[str, ...]) -> tuple[float, ...]:
    """Per-event information content (bits) of *tokens*, read online by the
    variable-order predictor. High where the next event surprises the model;
    falls as the model learns the piece's regularities."""
    predictor: _OnlinePredictor = _OnlinePredictor(
        max_order=IDYOM_MAX_ORDER, trust=IDYOM_ORDER_TRUST,
    )
    ic: list[float] = []
    history: list[str] = []
    for token in tokens:
        p: float = predictor.prob(history=tuple(history), token=token)
        assert p > 0.0, "predictor returned non-positive probability"
        ic.append(-math.log2(p))
        predictor.update(history=tuple(history), token=token)
        history.append(token)
    return tuple(ic)


def information_dynamics(tokens: tuple[str, ...]) -> float:
    """The interestingness term I: learning progress over the stream - the
    reduction in mean information content from the first half to the second.

    Cliche (constant stream): nothing to learn -> ~0. Noise (unlearnable):
    never improves -> ~0. Learnable-novel structure: the predictor improves
    because of the piece -> positive. The direct computable proxy for
    Schmidhuber's derivative-of-compression."""
    if len(tokens) < _MIN_STREAM_FOR_LEARNING:
        return 0.0
    ic: tuple[float, ...] = information_content(tokens=tokens)
    mid: int = len(ic) // 2
    first_mean: float = sum(ic[:mid]) / mid
    second_mean: float = sum(ic[mid:]) / (len(ic) - mid)
    return first_mean - second_mean


def reducibility(derivation: Derivation) -> float:
    """R(tree) = -log P(tree) under the PCFG. Lower is more coherent."""
    return -derivation.logprob


def selector_score(derivation: Derivation) -> tuple[float, float, float]:
    """(R, I, selector) for *derivation*. selector = -alpha*R + beta*I."""
    r_term: float = reducibility(derivation=derivation)
    tokens: tuple[str, ...] = tuple(r.function for r in derivation.regions)
    i_term: float = information_dynamics(tokens=tokens)
    selector: float = -SELECTOR_R_WEIGHT * r_term + SELECTOR_I_WEIGHT * i_term
    return r_term, i_term, selector
