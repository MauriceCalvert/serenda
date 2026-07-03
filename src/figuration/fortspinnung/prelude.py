"""The planned-prelude executor (prelude_planner_design.md sections 4-6).

Pure and deterministic (A005/A008): one loop over the compiler's PlanSteps,
each rendered by the period core's own per-chord renderer -- the planner
decides keys, bends, lock and arch; this loop only executes. After the lock's
final V7 it appends the held-tonic close in the final key: the single PAC,
the piece's one arrival (section 4f). The register arch and the carrier-swap
schedule span the WHOLE plan (the swap keeps trading across key seams)."""

from fractions import Fraction

from figuration.fortspinnung.engine import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.period import (
    CLOSE_DURATION,
    PeriodThreads,
    close_pac,
    render_chord,
)
from figuration.fortspinnung.plan import PlanStep


def render_prelude(
    *,
    plan: tuple[PlanStep, ...],
    head: HeadGesture,
    reg: RegisterProfile,
    base: Fraction,
    chords_per_lead: int | None = None,
) -> tuple[list[PeriodEvent], Fraction]:
    """The planned prelude's events from whole-note offset ``base``, and the
    offset just past its close. ``chords_per_lead`` set = the carrier-swap
    dialogue (each step's ``intensity`` is the follower's density); None = the
    static texture (``intensity`` is the bass density). The plan's ``solo``
    flags must form a prefix -- the opening flourish, nothing else."""
    assert plan, "an empty plan renders nothing -- compile a journey first"
    solo_flags: list[bool] = [ps.solo for ps in plan]
    solo_chords: int = solo_flags.index(False) if False in solo_flags else len(solo_flags)
    assert not any(solo_flags[solo_chords:]), (
        f"plan solo flags must be a prefix (the opening flourish); found solo "
        f"steps after step {solo_chords}"
    )
    span: Fraction = sum(head.rhythm, Fraction(0))
    st = PeriodThreads(octave_since=base)
    events: list[PeriodEvent] = []
    t: Fraction = base
    for i, ps in enumerate(plan):
        events.extend(render_chord(
            i, ps.step, key_pc=ps.key_pc, mode=ps.mode, head=head, reg=reg,
            onset=t, span=span, steps=len(plan), bass_intensity=ps.intensity,
            chords_per_lead=chords_per_lead, follower=ps.intensity,
            solo_chords=solo_chords, st=st))
        t += span
    events.extend(close_pac(reg=reg, key_pc=plan[-1].key_pc, mode=plan[-1].mode, t=t))
    return events, t + CLOSE_DURATION
