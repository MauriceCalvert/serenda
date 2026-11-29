"""The shape of a subject's line, named for the Composer's subject library filters (operator 2026-11-29).

Pure functions over a subject's PITCH LEVELS (diatonic steps from its first note), so one subject has one
shape however it is transposed. Three views of one line:

* `contour` -- where it goes: `level` (its whole range is within `LEVEL_RANGE` steps); `zigzag` (it turns
  direction `ZIGZAG_TURNS` times or more); `arch` / `valley` (one peak / dip inside the line, at least
  `SHAPE_DEPTH` steps beyond both ends); `rising` / `falling` (the last note `SHAPE_DEPTH` steps or more
  beyond the first); `meander` (the rest: at most two turns and no net direction).
* `opening` -- how it starts: the first interval is a `repeat` (0 steps), a `step` (1), a `third` (2) or a
  `leap` (a fourth or more).
* `span` -- its range from lowest to highest note: `narrow`, `medium` or `wide`.
"""

LEVEL_RANGE: int = 2
ZIGZAG_TURNS: int = 3
SHAPE_DEPTH: int = 2
OPENING_THIRD: int = 2
SPAN_NARROW_MAX: int = 4
SPAN_MEDIUM_MAX: int = 7


def contour(pitch_levels: list[int]) -> str:
    """The line's contour (module docstring)."""
    assert len(pitch_levels) >= 2, f"a subject line of {len(pitch_levels)} notes has no contour"
    p, n = pitch_levels, len(pitch_levels)
    high, low = max(p), min(p)
    if high - low <= LEVEL_RANGE:
        return "level"
    if sum(1 for a, b, c in zip(p, p[1:], p[2:]) if (b - a) * (c - b) < 0) >= ZIGZAG_TURNS:
        return "zigzag"
    peak: bool = 0 < p.index(high) < n - 1 and high - max(p[0], p[-1]) >= SHAPE_DEPTH
    dip: bool = 0 < p.index(low) < n - 1 and min(p[0], p[-1]) - low >= SHAPE_DEPTH
    if peak != dip:
        return "arch" if peak else "valley"
    net: int = p[-1] - p[0]
    return "rising" if net >= SHAPE_DEPTH else "falling" if net <= -SHAPE_DEPTH else "meander"


def opening(pitch_levels: list[int]) -> str:
    """How the line starts (module docstring)."""
    assert len(pitch_levels) >= 2, f"a subject line of {len(pitch_levels)} notes has no opening interval"
    size: int = abs(pitch_levels[1] - pitch_levels[0])
    return "repeat" if size == 0 else "step" if size == 1 else "third" if size == OPENING_THIRD else "leap"


def span(pitch_levels: list[int]) -> str:
    """The line's range class (module docstring)."""
    size: int = max(pitch_levels) - min(pitch_levels)
    return "narrow" if size <= SPAN_NARROW_MAX else "medium" if size <= SPAN_MEDIUM_MAX else "wide"
