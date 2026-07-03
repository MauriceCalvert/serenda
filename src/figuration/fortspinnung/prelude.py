"""The planned-prelude executor (prelude_planner_design.md sections 4-6).

Pure and deterministic (A005/A008): one loop over the compiler's PlanSteps,
each rendered by the period core's own per-chord renderer -- the planner
decides keys, bends, lock, textures and solo flags; this loop only executes.
Each step carries its OWN texture (finding #0120 Tier 1): ``lead_high`` None
renders the static texture (``intensity`` = the bass density), True/False the
carrier-swap dialogue with that voice leading (``intensity`` = the follower's
density); ``solo`` strips a chord to the lead alone. At every texture
boundary the dialogue's threaded memory is reset (boundary_reset). After the
lock's final V7 the executor appends the held-tonic close in the final key:
the single PAC, the piece's one arrival (section 4f). The register arch spans
the WHOLE plan."""

from fractions import Fraction

from figuration.fortspinnung.engine import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.period import (
    CLOSE_DURATION,
    PeriodThreads,
    arch_anchor,
    close_pac,
    render_chord,
    step_chord,
)
from figuration.fortspinnung.plan import PlanStep
from figuration.fortspinnung.slot_figure import figure_span
from figuration.fortspinnung.voicing import Spread, voice_spreads


def boundary_reset(st: PeriodThreads) -> None:
    """Clear the dialogue's threaded memory at a texture boundary: the
    answer's voice-leading state and the swap phase belong to the texture
    that just ended -- a following dialogue leg must open with a fresh
    statement-and-answer, never thread from notes heard under a different
    texture. The low-part seat and pedal-octave state survive (they belong
    to the low REGISTER, not to the dialogue)."""
    st.prev_foll, st.prev_lead, st.prev_high = None, None, None


def render_prelude(
    *,
    plan: tuple[PlanStep, ...],
    head: HeadGesture,
    reg: RegisterProfile,
    base: Fraction,
    voiced: bool = False,
) -> tuple[list[PeriodEvent], Fraction]:
    """The planned prelude's events from whole-note offset ``base``, and the
    offset just past its close. Every texture decision -- who leads, the
    densities, the solo chords, each chord's FIGURE (note value / rider, so
    each step's span is its own, step_spans) -- arrives compiled inside the
    plan; the executor dispatches each step and resets the dialogue's memory
    whenever the texture kind flips (static <-> dialogue). ``voiced`` (the
    voicing spine, grammar Step 0; default False is byte-identical)
    voice-leads a 5-pitch spread across the WHOLE plan -- threaded through
    unsounded stretches too, so every re-entry of the floor is voice-led --
    and deepens the static held floors into the 846 sustained dyad."""
    assert plan, "an empty plan renders nothing -- compile a journey first"
    spans: tuple[Fraction, ...] = step_spans(plan, head)
    spreads: tuple[Spread, ...] | None = None if not voiced else voice_spreads(
        chords=tuple((pcs, root if pin is None else pin) for pcs, root, pin in
                     (step_chord(ps.step, key_pc=ps.key_pc, mode=ps.mode) for ps in plan)),
        reg=reg, spans=spans, suspends=tuple(ps.suspend for ps in plan),
        floors=tuple(arch_anchor(reg, i, len(plan)) - reg.ladder_half
                     for i in range(len(plan))))
    st = PeriodThreads(octave_since=base)
    events: list[PeriodEvent] = []
    t: Fraction = base
    for i, ps in enumerate(plan):
        if i and (plan[i - 1].lead_high is None) != (ps.lead_high is None):
            boundary_reset(st)
        events.extend(render_chord(
            i, ps.step, key_pc=ps.key_pc, mode=ps.mode, head=head, reg=reg,
            onset=t, span=spans[i], steps=len(plan), bass_intensity=ps.intensity,
            lead_high=ps.lead_high, follower=ps.intensity, solo=ps.solo, st=st,
            spread=None if spreads is None else spreads[i], fig=ps.figure,
            next_bass_pc=_bass_pc_of(plan[i + 1]) if i + 1 < len(plan) else None))
        t += spans[i]
    events.extend(close_pac(reg=reg, key_pc=plan[-1].key_pc, mode=plan[-1].mode, t=t))
    return events, t + CLOSE_DURATION


def step_spans(plan: tuple[PlanStep, ...], head: HeadGesture) -> tuple[Fraction, ...]:
    """Each step's whole-note span under its own figure -- the harmonic rhythm
    follows the figure (an augmented chord lasts longer). The one clock the
    executor and any window-based analysis share."""
    return tuple(figure_span(ps.figure, head) for ps in plan)


def _bass_pc_of(ps: PlanStep) -> int:
    """The pitch class a step's low voice targets (pin, else root) -- the
    walking engine's arrival aim (finding #0121), in the step's OWN key."""
    pcs, root, pin = step_chord(ps.step, key_pc=ps.key_pc, mode=ps.mode)
    return root if pin is None else pin
