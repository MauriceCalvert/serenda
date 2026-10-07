"""Arc planner -- DramaturgicArc from named tension-curve templates.

Tension curves are data (A003): named piecewise-linear templates in
data/rhetoric/tension_curves.yaml, selected by the brief's
tension_curve field with the default coming from the affect's
default_tension_curve (v1_plan ruling 4). Spec:
docs/Tier4_Specs/arc_planner.md.
"""

import logging
from pathlib import Path

import yaml

from common.constants import _ROOT
from common.domain import DramaturgicArc, Instrument, Scoring

_logger: logging.Logger = logging.getLogger(__name__)

TENSION_CURVES_PATH: Path = _ROOT / "data" / "rhetoric" / "tension_curves.yaml"
# The shortest body an arc is planned over: the toccata's shortest drawn opening, 913's free line at the 32nd (3 bars)
# and a 4-bar Adagio opening (toccata.md S6e.2, his "(b) Bach's notes, 3 bars", 2026-10-07). A sanity floor: every
# other Form's own floor (MIN_BODY_BARS 8, its registry minimum) keeps it above this.
MIN_ARC_BARS: int = 7
MIN_REGISTER_WIDTH: int = 7

# The dramaturgic register apex sits at this fraction of a voice's planning band
# (#0018 ceiling; the 80th percentile keeps the climax off the extreme keys, and
# the v1_5 OD-C floor keeps it off the very bottom when the band is the full range).
REGISTER_APEX_FRACTION: float = 0.8


def voice_register_apex(inst: Instrument) -> int:
    """The voice's dramaturgic register apex -- ``REGISTER_APEX_FRACTION`` up its planning band.

    One definition shared by the arc (``plan_arc``) and the subject-draw register gate
    (``subject_source_register_admits``) so those two never drift (the same discipline
    ``weave_register.planned_apex`` keeps between the seat and the perforation check).

    **It is NOT the only apex in the tree, and the three are three JOBS, not three values of one
    thing** (#0516). On the harpsichord's right hand they read 78, 84 and 85:

    * this one, **78** -- authored, 80% up the planning band. Per CONSORT and seed-free, so it is
      what a blind pool filter can use: ``register_admits`` rejects a row whose best seat pokes
      above it *in every voice*, i.e. one no piece could place at all.
    * ``Instrument.planning_high()`` (``tessitura_high``), **84** -- the ceiling a line may not
      LIVE above (#0018/OD-4). It bounds bands, not peaks.
    * ``RegisterFrame.apex.midi_by_voice``, **85** -- MINED from the genre's own slice and drawn
      per piece and per seed: the ceiling the register plan's windows sit below (apex supremacy,
      ``plan_invariants_register._apex``), priced where the seat is chosen (#0514).

    The last two are deliberately allowed to differ by a visit's worth: a tessitura ceiling says
    where a line lives, an apex is where it goes once. A per-consort filter and a per-piece
    ceiling are not interchangeable and must not be unified -- the filter runs before any frame
    exists."""
    lo: int = inst.planning_low()
    hi: int = inst.planning_high()
    return lo + round(REGISTER_APEX_FRACTION * (hi - lo))


def load_tension_curve(
    name: str,
    curves_path: Path = TENSION_CURVES_PATH,
) -> list[tuple[float, float]]:
    """Load one named curve as (position, tension) control points."""
    assert curves_path.exists(), f"Tension curves not found: {curves_path}"
    with curves_path.open(encoding="ascii") as fh:
        data: dict = yaml.safe_load(fh)
    assert name in data, (
        f"Tension curve {name!r} not in {sorted(data)} ({curves_path})"
    )
    points: list[tuple[float, float]] = [
        (float(p[0]), float(p[1])) for p in data[name]["points"]
    ]
    assert len(points) >= 2, f"Curve {name!r} needs >= 2 points"
    assert points[0][0] == 0.0 and points[-1][0] == 1.0, (
        f"Curve {name!r} must span positions 0.0..1.0, got "
        f"{points[0][0]}..{points[-1][0]}"
    )
    for (x1, _), (x2, _) in zip(points, points[1:]):
        assert x1 < x2, f"Curve {name!r} positions not strictly ascending"
    for _, y in points:
        assert 0.0 <= y <= 1.0, f"Curve {name!r} tension {y} outside [0, 1]"
    return points


def _interpolate(points: list[tuple[float, float]], x: float) -> float:
    """Piecewise-linear interpolation over control points."""
    assert 0.0 <= x <= 1.0, f"position {x} outside [0, 1]"
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        if x1 <= x <= x2:
            t: float = (x - x1) / (x2 - x1)
            return y1 + t * (y2 - y1)
    assert False, f"position {x} not covered by control points {points}"


def plan_arc(
    total_bars: int,
    curve_name: str,
    scoring: Scoring,
) -> DramaturgicArc:
    """Build the DramaturgicArc from a named tension curve.

    curve[i] is the tension at bar i+1, sampled at normalised position
    i / (total_bars - 1). The climax bar is the (first) bar of maximum
    tension. Each voice's register apex is ``voice_register_apex`` -- the
    ``REGISTER_APEX_FRACTION`` mark up its own instrument's planning band.
    """
    assert total_bars >= MIN_ARC_BARS, (
        f"total_bars {total_bars} < minimum {MIN_ARC_BARS}"
    )
    points: list[tuple[float, float]] = load_tension_curve(name=curve_name)
    curve: list[float] = [
        _interpolate(points=points, x=i / (total_bars - 1))
        for i in range(total_bars)
    ]
    climax_bar: int = max(range(total_bars), key=lambda i: curve[i]) + 1

    voices: list[int] = sorted(scoring.assignments)
    # Apex PER VOICE from its OWN instrument's planning band (voice_register_apex).
    # For a 2-voice scoring this is byte-identical to the former upper/lower pair
    # (voice 0 = the upper instrument, the lowest voice = the lower); for a stepped
    # N-voice consort every distinct instrument seats its own voice, so the voices
    # separate by their own compasses with no shared-body collapse
    # (register_authority.md 6.8, three_voice_texture.md TV-3).
    register_apex: dict[int, int] = {
        v: voice_register_apex(scoring.assignments[v]) for v in voices
    }

    arc: DramaturgicArc = DramaturgicArc(
        climax_bar=climax_bar,
        tension_curve=curve,
        register_apex=register_apex,
    )
    _logger.debug(
        "arc: curve=%s climax_bar=%d apex=%s",
        curve_name, climax_bar, register_apex,
    )
    return arc


def tension_at(arc: DramaturgicArc, bar: int) -> float:
    """Tension at a 1-based bar."""
    if bar < 1 or bar > len(arc.tension_curve):
        raise IndexError(
            f"bar {bar} outside [1, {len(arc.tension_curve)}]"
        )
    return arc.tension_curve[bar - 1]


def _interp_centre_half(
    *,
    bar: int,
    climax_bar: int,
    total_bars: int,
    apex: int,
    start_centre: float,
    start_half: float,
    climax_half: float,
    end_centre: float,
    end_half: float,
) -> tuple[float, float]:
    """Interpolate (centre, half-width) for a bar along the arc.

    Rising leg (up to the climax bar): mid-register to apex, half-width
    from span/6 to 3 semitones. Falling leg: apex back to lower
    mid-register, half-width from 3 to span/8.
    """
    if bar <= climax_bar:
        frac: float = (
            (bar - 1) / (climax_bar - 1) if climax_bar > 1 else 1.0
        )
        c: float = start_centre + frac * (apex - start_centre)
        h: float = start_half + frac * (climax_half - start_half)
    else:
        frac = (bar - climax_bar) / max(1, total_bars - climax_bar)
        c = apex + frac * (end_centre - apex)
        h = climax_half + frac * (end_half - climax_half)
    return (c, h)


def register_target(
    arc: DramaturgicArc,
    voice: int,
    bar: int,
    scoring: Scoring,
    total_bars: int,
) -> tuple[int, int]:
    """(min_midi, max_midi) for *voice* at *bar*.

    Linear interpolation between bar 1 (instrument mid-register),
    the climax bar (apex +/- 3 semitones), and the final bar (lower
    mid-register). Always within the instrument's sounding range and
    at least MIN_REGISTER_WIDTH semitones wide.
    """
    assert voice in scoring.assignments, (
        f"voice {voice} not in scoring.assignments {sorted(scoring.assignments)}"
    )
    assert 1 <= bar <= total_bars, f"bar {bar} outside [1, {total_bars}]"
    inst = scoring.assignments[voice]
    lo: int = inst.sounding_low
    hi: int = inst.sounding_high
    span: int = hi - lo
    centre: float = (lo + hi) / 2

    assert voice in arc.register_apex, (
        f"voice {voice} not in arc.register_apex {sorted(arc.register_apex)}"
    )
    apex: int = arc.register_apex[voice]

    start_centre: float = centre
    start_half: float = span / 6
    climax_half: float = 3.0
    end_centre: float = centre - span / 8
    end_half: float = span / 8

    c, h = _interp_centre_half(
        bar=bar,
        climax_bar=arc.climax_bar,
        total_bars=total_bars,
        apex=apex,
        start_centre=start_centre,
        start_half=start_half,
        climax_half=climax_half,
        end_centre=end_centre,
        end_half=end_half,
    )

    t_lo: int = round(c - h)
    t_hi: int = round(c + h)
    # Clamp into the PLANNING band -- the tessitura ceiling (#0018)
    # and floor (v1_5 OD-C) when declared -- then enforce min width.
    hi_plan: int = inst.planning_high()
    lo_plan: int = inst.planning_low()
    t_lo = max(lo_plan, min(t_lo, hi_plan - MIN_REGISTER_WIDTH))
    t_hi = min(hi_plan, max(t_hi, t_lo + MIN_REGISTER_WIDTH))
    assert t_hi - t_lo >= MIN_REGISTER_WIDTH, (
        f"register for voice {voice} at bar {bar} narrower than "
        f"{MIN_REGISTER_WIDTH}: ({t_lo}, {t_hi})"
    )
    assert lo <= t_lo and t_hi <= hi, (
        f"register ({t_lo}, {t_hi}) outside instrument range ({lo}, {hi})"
    )
    return (t_lo, t_hi)
