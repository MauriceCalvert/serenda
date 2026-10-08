"""Band-conditioned inverse-CDF draws for the register frame (register_authority_specs.md
S12.2 B.3, S12.0.3).

Two draws the frame's contracted axes use instead of the k=3 hull blend (which contracts
variety to ~0.6x, operator ruling 2026-08-27 Q1): a fixed-consumption inverse-CDF quantile
over an empirical sample (NEVER rejection sampling, design S12 risk 2), and a MODE separation
for the home marginal. `voice_planning_band` cannot separate the prelude hull's bimodality
(lute BWV 995-999 upper home ~60 vs harpsichord ~70) because the harpsichord's per-hand bands
(RH [53,84]) contain both modes -- so `band_nearest_mode` splits the marginal at its valley and
keeps the mode nearest the composing instrument's per-voice band CENTRE (the design S4.1/S6.9
keyboard-vs-consort band fix inside one slice). A unimodal marginal (the invention slice) is
returned whole -- the split is a no-op. The valley is the widest gap that leaves a POPULATION on
both sides: a gap isolating one movement marks an outlier, never a register world (the 2026-10-09
re-mine: BWV 924a's upper home 66.0 narrowed the lute valley to 3.73 st, BWV 847's lone 76.7 sat
3.84 st above the rest, and the widest-gap split cut 847 off and kept the lutes).
"""
import random
from statistics import median

# A gap this many semitones wide separates two register "worlds". Calibrated on the MEASURED
# per-voice lute/harpsichord valleys (S2, seed-15 bass contamination): the prelude UPPER valley is
# 5.03 st but the prelude LOWER (bass) valley is only 2.14 st (the lute basses BWV 995/997/998/999
# at 43.8-45.1 sit just below the harpsichord bass mode ~53) -- the design's original 3.0 floor
# assumed the upper 5-11 st valley and so silently pooled the lute basses into every bass draw. 2.0
# fires the 2.14 st prelude-bass split AND stays below the invention-lower 1.6 st widest gap (which
# the 3x-median-gap ratio alone would spuriously split), so no genuinely unimodal marginal splits.
# D018-legal feasibility bound; the ratio guard below still gates small-sample noise.
_MODE_SPLIT_MIN_ST: float = 2.0
# ...and the gap must also exceed this multiple of the median adjacent gap, so small-sample
# noise in a genuinely unimodal marginal (the n=15 inventions) never spuriously splits.
_MODE_SPLIT_GAP_RATIO: float = 3.0
# The fewest movements a side of the split must keep to be a mode: one movement is that movement.
_MODE_MIN_MEMBERS: int = 2


def band_nearest_mode(*, values: list[float], band_centre: float) -> list[float]:
    """The sub-population of *values* forming the mode nearest *band_centre*, splitting the
    marginal at its valley when one exists; the whole marginal when it is unimodal."""
    assert values, "empty home marginal -- the loader should have thrown first"
    ordered = sorted(values)
    if len(ordered) < 3:
        return ordered
    gaps = [(ordered[i + 1] - ordered[i], i) for i in range(len(ordered) - 1)]
    med = median(g for g, _ in gaps) or 0.0
    valleys = [(g, i) for g, i in gaps
               if i + 1 >= _MODE_MIN_MEMBERS and len(ordered) - (i + 1) >= _MODE_MIN_MEMBERS]
    if not valleys:
        return ordered
    widest, cut = max(valleys)
    if widest < _MODE_SPLIT_MIN_ST or widest < _MODE_SPLIT_GAP_RATIO * med:
        return ordered
    low, high = ordered[:cut + 1], ordered[cut + 1:]
    return low if abs(_mean(low) - band_centre) <= abs(_mean(high) - band_centre) else high


def quantile_draw(*, rng: random.Random, values: list[float],
                  lo: float | None = None, hi: float | None = None) -> float:
    """A fixed-consumption inverse-CDF draw over the empirical *values* (one rng.random()).

    Truncation to [lo, hi] restricts the SAMPLE first (never a post-draw clamp that piles mass
    on an edge). An empty truncation -- the window [lo, hi] excludes the whole sample -- returns
    the UNCLAMPED median: the honest central estimate, NOT clamped onto the [lo, hi] edge. Clamping
    would silently seat a degenerate value at the band boundary and hide the infeasibility (the same
    silent-degradation the apex clamp caused, finding #0335); returning the true median instead lets
    the caller's rung-0 feasibility check catch an out-of-band result and redraw or throw."""
    assert values, "quantile_draw needs a non-empty sample"
    sample = sorted(v for v in values
                    if (lo is None or v >= lo) and (hi is None or v <= hi))
    if not sample:
        return median(values)
    if len(sample) == 1:
        return sample[0]
    u = rng.random()
    pos = u * (len(sample) - 1)
    low_i = int(pos)
    frac = pos - low_i
    return sample[low_i] + frac * (sample[low_i + 1] - sample[low_i])


def _mean(xs: list[float]) -> float:
    return sum(xs) / len(xs)
