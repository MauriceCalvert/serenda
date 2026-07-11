"""The fortspinnung tower's plan/render split (the planner-first canonicalisation,
genre_taxonomy.md S7).

``compose_full_prelude`` used to FUSE planning (the PlanStep stream) and note
rendering in one call, so the registry seams re-ran the whole composition up to
four times and reverse-engineered a FormalPlan from the finished events. The two
halves are now first-class objects: ``plan_full_prelude`` (full_prelude.py) builds
a ``TowerPlan`` -- the PlanStep stream plus every render parameter and the timing --
WITHOUT rendering a note, and ``render_full_prelude`` (here) turns that plan into
events. The registry plans cheaply in every seam and renders ONCE (render_body),
so planning precedes rendering (A008) and the plan is the single source both the
harmonic grid and the notes derive from.
"""

from dataclasses import dataclass
from fractions import Fraction

from figuration.fortspinnung.engine_library import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.fill import vordersatz_fill
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.plan import PlanStep
from figuration.fortspinnung.prelude import render_prelude


@dataclass(frozen=True)
class TowerPlan:
    """One planned full-length prelude: the PlanStep stream, every parameter the
    executor needs, and the timing derived from the plan on the shared step_spans
    clock. Built by plan_full_prelude WITHOUT rendering; consumed by
    render_full_prelude, which asserts its rendered end matches ``end`` -- the
    cross-check that replaces trusting determinism across independent tower runs.

    ``climax``/``pedal_ramp``/``cadence``/``bass_climax``/``voiced`` are the render
    knobs the plan phase decides; ``vlen`` is the fore-statement length (0 = no
    Vordersatz) and ``fill_level`` its 2.5-voice inner fill; ``spans``/``onsets``
    are the per-step whole-note timing and ``end`` the offset just past the close
    (period_cadence.close_end, computed from the plan)."""

    plan: tuple[PlanStep, ...]
    head: HeadGesture
    reg: RegisterProfile
    voiced: bool
    climax: tuple[int, int]
    pedal_ramp: tuple[int, int] | None
    cadence: bool
    bass_climax: bool
    vlen: int
    fill_level: str
    spans: tuple[Fraction, ...]
    onsets: tuple[Fraction, ...]
    end: Fraction
    # The Rameau ``pedal_leap`` low carrier's wide-leap head (heads.leaping_head):
    # when set, the carrier-swap dialogue rides it for the LOW lead and holds the
    # follower pedal. None (default) = the classic stepwise carrier, byte-identical.
    leap_head: HeadGesture | None = None


def render_full_prelude(tp: TowerPlan) -> list[PeriodEvent]:
    """The tower's RENDER half: the executor over the planned steps, plus the
    2.5-voice Vordersatz fill (only when the plan carries a fore-statement). Asserts
    the executor's own end matches the plan's predicted ``end`` (period_cadence.
    close_end), so a divergence between the planner's sizing and the executor's
    close is caught here rather than trusted across independent runs."""
    events, end = render_prelude(
        plan=tp.plan, head=tp.head, reg=tp.reg, base=Fraction(0), voiced=tp.voiced,
        climax=tp.climax, pedal_ramp=tp.pedal_ramp, cadence=tp.cadence,
        bass_climax=tp.bass_climax, leap_head=tp.leap_head)
    assert end == tp.end, (
        f"tower render end {end} != planned end {tp.end}: period_cadence.close_end "
        f"disagrees with render_prelude's close -- keep the two in lockstep"
    )
    if not tp.vlen:
        return events
    # The pseudo-3rd fill voice under the fore-statement only (the spin stays two
    # sounding voices); it inspects the emitted lines, so it lives on the render side.
    voice0: list[PeriodEvent] = [e for e in events if e.voice == 0]
    voice1: list[PeriodEvent] = [e for e in events if e.voice == 1]
    return events + vordersatz_fill(
        level=tp.fill_level, vordersatz=tp.plan[:tp.vlen],
        onsets=tp.onsets[:tp.vlen], spans=tp.spans[:tp.vlen], reg=tp.reg,
        voice0=voice0, voice1=voice1)
