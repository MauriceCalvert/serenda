# lawcheck: M008 analysis tool
"""M1 -- homes, shape, apex, opening, sectional shift, gap (register-frame mine, S0).

Per movement, per voice ROLE (upper/lower by median pitch): the frame parameters the S1
draw needs. Pre-registration: `planner_authority_measurements.md` sec 11.1. Everything is
computed from the per-bar sounding centre (mean MIDI over the voice's onsets in the bar).

Shape thresholds are PRE-COMMITTED here (the adversary's first target) -- changing them
after seeing the tables would break the measured-once freeze.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from statistics import mean, pstdev

from mine_register_common import TwoVoice, per_bar_ceiling, per_bar_centres, quantiles

_NEAR_MAX_ST = 1.0        # near-max set = bars whose CEILING is within this of the piece max
_FLAT_APEX_ST = 2.0       # apex height (ceiling - home) below this = flat shape
_LATE_FIRST = 0.60        # late_singleton needs first-attain at/after this
_LATE_ATTAIN = 2          # ...and at most this many attain bars
_CORRIDOR_FIRST = 0.35    # early_corridor needs first-attain at/before this
_CORRIDOR_ATTAIN = 3      # ...and at least this many attain bars


def _pos_frac(bar: int, total_bars: int) -> float:
    """Position of a bar in the movement, 0 at bar 1, 1 at the last bar."""
    return 0.0 if total_bars <= 1 else (bar - 1) / (total_bars - 1)  # lawcheck: L028 position fraction (bar index / bar count, dimensionless)


def shape_class(*, apex_h: float, first_attain: float, attain_count: int) -> str:
    """early_corridor | mid_crest | late_singleton | flat (sec 11.1 pre-committed rules).

    Over the per-bar CEILING series: a bar attains when its highest note reaches within
    `_NEAR_MAX_ST` of the voice's piece maximum."""
    if apex_h < _FLAT_APEX_ST:
        return "flat"
    if attain_count <= _LATE_ATTAIN and first_attain >= _LATE_FIRST:
        return "late_singleton"
    if first_attain <= _CORRIDOR_FIRST and attain_count >= _CORRIDOR_ATTAIN:
        return "early_corridor"
    return "mid_crest"


@dataclass(frozen=True)
class VoiceM1:
    home: float          # body-only mean per-bar CENTRE (the plateau centre)
    home_sd: float
    home_whole: float    # whole-movement mean centre (includes the close)
    shape: str
    apex_h: float        # body piece CEILING - home centre
    apex_frac: float     # position of the first bar attaining the body ceiling
    first_attain: float  # position of the first near-ceiling bar
    last_attain: float
    attain_count: int    # near-ceiling bars (touch within 1 st of the piece max)
    diameter: int        # bar span of the near-ceiling set
    crest_delta: float   # whole ceiling - body ceiling (the gather crest; 0 with no close)
    opening: float | None       # (bars 1-2 centre) - home; None if no onsets there
    half_delta: float | None    # (2nd-half mean centre) - (1st-half mean centre)
    n_body_bars: int


def _voice(centres: dict[int, float], ceilings: dict[int, int], total_bars: int,
           exclude: set[int]) -> VoiceM1 | None:
    """One voice's M1 vector, or None if too sparse to shape. Home/opening/half from
    CENTRES; shape/apex from the per-bar CEILING. `exclude` = the close window AND the final
    cadence bar (one baseline for all axes, matching M5 -- the final bar's octave-drop must
    not drag the home down)."""
    body_c = {b: c for b, c in centres.items() if b not in exclude}
    body_ceil = {b: c for b, c in ceilings.items() if b not in exclude}
    if len(body_c) < 4 or not body_ceil:
        return None
    home = mean(body_c.values())
    home_sd = pstdev(body_c.values()) if len(body_c) > 1 else 0.0
    peak = max(body_ceil.values())
    near = sorted(b for b, c in body_ceil.items() if c >= peak - _NEAR_MAX_ST)
    apex_bar = min(b for b, c in body_ceil.items() if c == peak)
    first_attain = _pos_frac(near[0], total_bars)
    apex_h = peak - home
    shape = shape_class(apex_h=apex_h, first_attain=first_attain, attain_count=len(near))
    opening_bars = [centres[b] for b in (1, 2) if b in centres]
    opening = (mean(opening_bars) - home) if opening_bars else None
    mid = total_bars // 2  # lawcheck: L028 half-split midpoint bar from the bar count
    first_half = [c for b, c in centres.items() if b <= mid]
    second_half = [c for b, c in centres.items() if b > mid]
    half_delta = (mean(second_half) - mean(first_half)) if first_half and second_half else None
    return VoiceM1(
        home=home, home_sd=home_sd, home_whole=mean(centres.values()), shape=shape,
        apex_h=apex_h, apex_frac=_pos_frac(apex_bar, total_bars),
        first_attain=first_attain, last_attain=_pos_frac(near[-1], total_bars),
        attain_count=len(near), diameter=near[-1] - near[0],
        crest_delta=float(max(ceilings.values()) - peak),
        opening=opening, half_delta=half_delta, n_body_bars=len(body_c))


@dataclass(frozen=True)
class MovementM1:
    movement_id: int
    total_bars: int
    log_bars: float
    upper: VoiceM1
    lower: VoiceM1
    gap_q: tuple[float, float, float]   # per-bar (upper - lower) p10/p50/p90


def measure(tv: TwoVoice, exclude: set[int]) -> MovementM1 | None:
    """M1 for one movement, or None if either voice is too sparse. `exclude` = the close
    window plus the final cadence bar (the driver unions them)."""
    uc, lc = per_bar_centres(tv.upper), per_bar_centres(tv.lower)
    upper = _voice(uc, per_bar_ceiling(tv.upper), tv.total_bars, exclude)
    lower = _voice(lc, per_bar_ceiling(tv.lower), tv.total_bars, exclude)
    if upper is None or lower is None:
        return None
    gaps = [uc[b] - lc[b] for b in uc.keys() & lc.keys()]
    gq = quantiles(gaps, (0.10, 0.50, 0.90)) if gaps else [float("nan")] * 3
    return MovementM1(
        movement_id=tv.movement_id, total_bars=tv.total_bars,
        log_bars=math.log(tv.total_bars), upper=upper, lower=lower,
        gap_q=(gq[0], gq[1], gq[2]))
