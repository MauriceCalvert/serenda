"""The SWEEP's contour (docs/Tier3_Design/toccata.md S6c.3, S6d.3): four waypoints in time and pitch -- the start, the
apex, the nadir and the landing -- placed by the drawn witness's shares inside the hands' tessitura, and the band
the line may take around them. Split out of `realizer.sweep_line` at the M008 gate.
"""
from __future__ import annotations

from common.domain import Scoring
from common.domain_sweep import SweepPlan
from common.section_parts import section_parts
from realizer.line_steps import hand_range
from tracer import NULL_TRACER, Tracer



_BAND_SLACK: int = 2            # semitones the line may pass the contour's apex or nadir (a whole tone)


def contour(*, plan: SweepPlan, end: int, low: int, high: int,
             tracer: Tracer) -> tuple[tuple[float, float], ...]:
    """The four (share of the line, MIDI) waypoints, the end fixed on the landing note."""
    draw = plan.draw
    compass: int = min(draw.compass, high - low)
    wanted: float = end - draw.end_height * compass
    nadir: float = min(max(wanted, float(low), float(end - compass)), float(high - compass), float(end))
    if nadir != wanted or compass != draw.compass:
        tracer.trace_decision(
            f"L2v sweep {draw.witness}: compass {draw.compass} placed with its nadir at {nadir:.0f} (wanted "
            f"{wanted:.0f}) to keep it inside the tessitura {low}-{high} under the landing {end}")
    apex: float = nadir + compass
    start: float = nadir + draw.start_height * compass
    return tuple(sorted([(0.0, start), (draw.apex_at, apex), (draw.nadir_at, nadir), (1.0, float(end))]))


def anchor(points: tuple[tuple[float, float], ...], share: float) -> float:
    """The contour's pitch at *share* of the line (linear between waypoints)."""
    for (t0, p0), (t1, p1) in zip(points, points[1:]):
        if t0 <= share <= t1:
            return p0 if t1 == t0 else p0 + (p1 - p0) * (share - t0) / (t1 - t0)
    return points[-1][1]


def keyboard(*, scoring: Scoring) -> tuple[dict[int, tuple[int, int]], tuple[int, int]]:
    """Each OUTER part's hand range (the hand rule reads it), and the tessitura band the contour is placed in. The
    sweep runs in the two hand-bound outer parts only (toccata.md S6e.4 item 2): an inner part either hand may play
    rides the whole keyboard and would take every run."""
    compasses = {voice: hand_range(scoring=scoring, voice=voice) for voice in section_parts(scoring=scoring).outer}
    band: tuple[int, int] = (
        min(scoring.assignments[v].tessitura_low or compasses[v][0] for v in compasses),
        max(scoring.assignments[v].tessitura_high or compasses[v][1] for v in compasses))
    return compasses, band


def planned_band(*, plan: SweepPlan, scoring: Scoring) -> tuple[int, int]:
    """The pitches the line may take: the contour's lowest to highest waypoint, a whole tone of slack either side,
    never past the keyboard. A plan-time fact (the close reads the line's floor from it, S6d.6)."""
    compasses, band = keyboard(scoring=scoring)
    points = contour(plan=plan, end=plan.target - plan.draw.landing_step, low=band[0], high=band[1],
                      tracer=NULL_TRACER)
    pitches: list[float] = [p for _t, p in points]
    return (max(min(c[0] for c in compasses.values()), int(min(pitches)) - _BAND_SLACK),
            min(max(c[1] for c in compasses.values()), int(max(pitches) + 0.5) + _BAND_SLACK))
