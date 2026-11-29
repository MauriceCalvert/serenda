# lawcheck: M008 analysis tool
"""M5 -- the gather (register-frame mine, S0).

Two columns, per the design's gather-as-destination note (sec 4.2): the per-voice register
SLOPE into the final cadence over the mined close window, AND the single HINGE step (the
gather's one big move). Plus the S5 admission target: each voice's final-cadence-bar
register relative to its home. Pre-registration: `planner_authority_measurements.md` sec 11.5.

The close window is mined per movement (never a fixed 2-6). The final-bar-relative-to-home
column is measured over every movement (the octave-plus bass drop is a signature); the
slope/hinge only over movements that carry a close run (the lead-in walk).
"""
from __future__ import annotations

from dataclasses import dataclass
from statistics import mean

from mine_register_common import TwoVoice, per_bar_centres


def _slope(points: list[tuple[int, float]]) -> float:
    """OLS slope of centre vs bar over the gather points (st/bar); 0 if <2 points."""
    if len(points) < 2:
        return 0.0
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    mx, my = mean(xs), mean(ys)
    denom = sum((x - mx) ** 2 for x in xs)
    return 0.0 if denom == 0 else sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / denom


def _hinge(points: list[tuple[int, float]]) -> float:
    """The largest signed bar-to-bar centre step across the gather (the one big move)."""
    steps = [points[i + 1][1] - points[i][1] for i in range(len(points) - 1)]
    return max(steps, key=abs) if steps else 0.0


@dataclass(frozen=True)
class VoiceM5:
    final_rel_home: float | None   # final cadence bar centre - home (the S5 admission target)
    slope: float | None            # centre slope over the gather (None if no close window)
    hinge: float | None            # largest signed step over the gather


def _voice(centres: dict[int, float], close: set[int], final_bar: int) -> VoiceM5:
    body = {b: c for b, c in centres.items() if b not in close and b != final_bar}
    home = mean(body.values()) if body else None
    final_rel = (centres[final_bar] - home) if (final_bar in centres and home is not None) else None
    if not close:
        return VoiceM5(final_rel_home=final_rel, slope=None, hinge=None)
    gather_bars = sorted(close) + [final_bar]
    points = [(b, centres[b]) for b in gather_bars if b in centres]
    if len(points) < 2:
        return VoiceM5(final_rel_home=final_rel, slope=None, hinge=None)
    return VoiceM5(final_rel_home=final_rel, slope=_slope(points), hinge=_hinge(points))


@dataclass(frozen=True)
class MovementM5:
    movement_id: int
    close_len: int
    upper: VoiceM5
    lower: VoiceM5


def measure(tv: TwoVoice, close: set[int], final_bar: int) -> MovementM5:
    """M5 for one movement (call only when a final cadence bar exists)."""
    return MovementM5(
        movement_id=tv.movement_id, close_len=len(close),
        upper=_voice(per_bar_centres(tv.upper), close, final_bar),
        lower=_voice(per_bar_centres(tv.lower), close, final_bar))
