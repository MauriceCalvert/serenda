"""Place the corpus's empirical register observations inside a part's physical window."""

from math import ceil, floor
from random import Random

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from planner.register_frame_quantile import band_nearest_mode, quantile_draw


def home_sample(*, values: list[float], band_centre: float, low: float, high: float) -> list[float]:
    """Prefer native observations in the nearest mode; where none fit, admit their octave images.

    The octave is common to the selected layer, so a mode keeps the spacing of its observations.
    An impossible window returns the source mode for the existing rung-zero refusal to diagnose.
    """
    mode = band_nearest_mode(values=values, band_centre=band_centre)
    if any(low <= value <= high for value in mode):
        return mode
    if any(low <= value <= high for value in values):
        return values
    octave = PIECE_OCTAVE_SEMITONES
    lower = ceil((low - max(mode)) / octave)
    upper = floor((high - min(mode)) / octave)
    shifts = sorted(range(lower, upper + 1), key=abs)
    for shift in shifts:
        projected = [value + shift * octave for value in mode]
        if any(low <= value <= high for value in projected):
            return projected
    return mode


def draw_home_centre(*, values: list[float], band: tuple[int, int], half_width: int,
                     upper: float, rng: Random) -> float:
    """Quantile of corpus homes admitted by the band, apex and already placed upper part."""
    lo, hi = band
    low, high = lo + half_width, min(hi - half_width, upper)
    candidates = home_sample(values=values, band_centre=(lo + hi) / 2, low=low, high=high)
    return quantile_draw(rng=rng, values=candidates, lo=low, hi=high)
