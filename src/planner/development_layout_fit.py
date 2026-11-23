"""Seat an ordered development walk at its actual drawn lengths."""

from collections.abc import Callable
from fractions import Fraction
from itertools import product

from common.domain import GROUND_DEVICES
from planner.development_panels import PanelCorpus
from planner.development_spread import apportion, panel_caps
from planner.development_tiler import SegmentLayout, lay_out


def fit_walk(
    *, segments: list[range], caps: list[int], panels: int,
    devices: tuple[str, ...], panel_bars: tuple[int, ...], minimum: int,
    far_point: int | None, pile_opener: int,
) -> tuple[list[int], tuple[SegmentLayout, ...]] | None:
    """Maximise the divisor preference over partitions that fit the whole walk."""
    preferred = apportion(segments=segments, caps=caps, panels=panels)
    if preferred is None:
        return None

    def layout(quotas: list[int]) -> tuple[SegmentLayout, ...] | None:
        return lay_out(segments=segments, devices=devices, panel_bars=panel_bars,
                       quotas=quotas, minimum=minimum, far_point=far_point, pile_opener=pile_opener)

    if (placed := layout(preferred)) is not None:
        return preferred, placed
    # Each extra panel contributes the same marginal score as in the divisor rule.
    def rank(quotas: tuple[int, ...]) -> tuple[Fraction, tuple[int, ...]]:
        score = sum((Fraction(len(segment), position) for segment, quota in zip(segments, quotas, strict=True)
                     for position in range(1, quota + 1)), Fraction())
        return score, quotas[::-1]

    candidates = (quotas for quotas in product(*(range(cap + 1) for cap in caps))
                  if sum(quotas) == panels)
    for quotas in sorted(candidates, key=rank, reverse=True):
        if (placed := layout(list(quotas))) is not None:
            return list(quotas), placed
    return None

def prefix_fit(*, segments: list[range], corpus: PanelCorpus, entry_bars: int,
               floor: int, far_point: int | None, opener: int) -> Callable[[tuple[str, ...]], bool]:
    """Bound the walk at source by the shortest authored panel lengths that could seat it."""
    minimum = entry_bars + floor

    def fits(devices: tuple[str, ...]) -> bool:
        if not any(device in GROUND_DEVICES for device in devices):
            return True
        lengths = tuple(0 if device in GROUND_DEVICES else
                        entry_bars + min(bars for bars in corpus.span_runs[device] if bars >= floor)
                        for device in devices)
        caps = panel_caps(segments=segments, devices=devices, far_point=far_point,
                          minimum=minimum, pile_opener=opener, corpus=corpus)
        return fit_walk(segments=segments, caps=caps, panels=sum(bars > 0 for bars in lengths),
                        devices=devices, panel_bars=lengths, minimum=minimum,
                        far_point=far_point, pile_opener=opener) is not None

    return fits
