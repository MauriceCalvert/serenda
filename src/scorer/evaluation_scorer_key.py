"""Krumhansl key-profile correlation for the evaluation scorer.

Split out of evaluation_scorer for M008; the public scorer re-imports
_key_correlation so the module path is unchanged for callers.
"""

from common.constants import KRUMHANSL_MAJOR, KRUMHANSL_MINOR
from common.domain import Note
from theory.harmony import parse_key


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
