"""Falsifiable fixture for the distinctiveness scorer (gesture_design.md sec.4/sec.9).

REQUIRED check: a Bach-characteristic head (here a lamento-style descent that
is frequent in Bach and rare elsewhere) must outrank a plain ascending scale
that is ubiquitous in everyone. If a generic scale outranks the characteristic
figure, the distinctiveness term is mis-weighted.

Falsifiability: the scale has the HIGHER raw Bach count, so a pure-frequency
ranker would put it first. The checks below reject that ranker -- they pass
only because rank multiplies by max(0, distinctiveness).
"""
from collections import Counter
from typing import Tuple

from corpus.pipeline.distinctiveness import score
from corpus.pipeline.mine import MinedFigure, Occurrence


def _figure(signature: str, intervals: Tuple[int, ...], count: int) -> MinedFigure:
    """A figure with `count` occurrences spread over `count` distinct pieces."""
    figure = MinedFigure(signature=signature, intervals=intervals)
    for piece_id in range(count):
        figure.occurrences.append(Occurrence(
            piece_id=piece_id,
            source_file=f"{signature}_{piece_id}.mid",
            first_bar=1,
            last_bar=1,
            is_clean=True,
            tonic="C",
            mode="major",
            is_chromatic=False,
        ))
    figure.clean_fine = Counter({(0.125,) * (len(intervals) + 1): count})
    return figure


# Ubiquitous ascending scale: common in Bach AND in the baseline.
_SCALE = ("scale", (10, 10, 10), 80)
# Lamento-style chromatic descent: frequent in Bach, almost absent elsewhere.
_LAMENTO = ("lamento", (-5, -5, -5), 20)

_BACH_TOTAL = 1000
_BASELINE_TOTAL = 1000


def _scored():
    bach = {
        _SCALE[0]: _figure(*_SCALE),
        _LAMENTO[0]: _figure(*_LAMENTO),
    }
    baseline = {
        _SCALE[0]: _figure(_SCALE[0], _SCALE[1], 80),   # just as common outside Bach
        _LAMENTO[0]: _figure(_LAMENTO[0], _LAMENTO[1], 1),  # rare outside Bach
    }
    return score(bach, _BACH_TOTAL, baseline, _BASELINE_TOTAL)


def check_characteristic_figure_outranks_generic_scale() -> None:
    scored = _scored()
    by_sig = {s.figure.signature: s for s in scored}
    assert "lamento" in by_sig and "scale" in by_sig, "both figures must pass the favourite gate"
    assert by_sig["lamento"].rank > by_sig["scale"].rank, (
        f"lamento rank {by_sig['lamento'].rank:.3f} must exceed scale rank "
        f"{by_sig['scale'].rank:.3f} -- distinctiveness mis-weighted"
    )
    assert scored[0].figure.signature == "lamento", "lamento must sort first"


def check_pure_frequency_would_be_wrong() -> None:
    """Guard: confirms the test is not vacuous -- frequency alone disagrees."""
    scored = _scored()
    by_sig = {s.figure.signature: s for s in scored}
    assert by_sig["scale"].own_count > by_sig["lamento"].own_count, (
        "fixture invalid: scale must have the higher raw count for the check to bite"
    )


def check_ubiquitous_scale_scores_near_zero() -> None:
    scored = _scored()
    by_sig = {s.figure.signature: s for s in scored}
    assert abs(by_sig["scale"].distinctiveness) < 0.05, (
        "a figure equally common in Bach and baseline must have ~0 distinctiveness"
    )
    assert by_sig["scale"].rank == 0.0, "zero distinctiveness must yield zero rank"
