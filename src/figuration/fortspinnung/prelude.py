"""The planned-prelude executor (prelude_planner_design.md sections 4-6).

Pure and deterministic (A005/A008): one loop over the compiler's PlanSteps,
each rendered by the period core's own per-chord renderer -- the planner
decides keys, bends, lock, textures and solo flags; this loop only executes.
Each step carries its OWN texture (finding #0120 Tier 1): ``lead_high`` None
renders the static texture (``intensity`` = the bass density), True/False the
carrier-swap dialogue with that voice leading (``intensity`` = the follower's
density); ``solo`` strips a chord to the lead alone. At every texture
boundary the dialogue's threaded memory is reset (st.texture_boundary). After the
lock's final V7 the executor appends the held-tonic close in the final key:
the single PAC, the piece's one arrival (section 4f). The register arch spans
the WHOLE plan."""

from fractions import Fraction

from figuration.fortspinnung.arch import arch_anchor, bass_widen_drop
from figuration.fortspinnung.engine_library import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.period import (
    CLOSE_DURATION,
    PeriodThreads,
    cadential_close,
    close_pac,
    render_chord,
    step_chord,
)
from figuration.fortspinnung.plan import PlanStep
from figuration.fortspinnung.slot_figure import figure_span
from figuration.fortspinnung.voicing import Spread, voice_spreads


def _widen_bass(chord: list[PeriodEvent], drop: int, floor: int) -> list[PeriodEvent]:
    """Transfer a chord's low voice (voice 1) down by ``drop`` semitones -- the
    fix A widening register transfer -- but never below ``floor`` (the register's
    bass floor: the low, boxed ``low`` profile has no room for a full octave, so a
    note that would sink into subcontra keeps its pitch instead). Voice 0 (the
    figure) is untouched and the pitch class is preserved (``drop`` is a multiple
    of 12). ``drop`` 0 is a no-op (byte-identical)."""
    if drop == 0:
        return chord
    return [e if e.voice != 1 or e.midi + drop < floor
            else PeriodEvent(e.onset, e.duration, e.midi + drop, 1)
            for e in chord]


def _boundary_pitches(chord: list[PeriodEvent], prev_lead: int | None,
                      prev_bass: int | None) -> tuple[int | None, int | None]:
    """The chord's last-sounding lead (voice 0) and bass (voice 1) pitches -- the
    boundary vertical the NEXT chord's ornament entry checks for parallel perfects
    (bass_ornament, #0122). A voice silent this chord (a solo lead, a tacit bass)
    keeps its previous value so the check spans the real gap."""
    v0 = [e for e in chord if e.voice == 0]
    v1 = [e for e in chord if e.voice == 1]
    return (max(v0, key=lambda e: e.onset).midi if v0 else prev_lead,
            max(v1, key=lambda e: e.onset).midi if v1 else prev_bass)


def climax_span(plan: tuple[PlanStep, ...], lock_len: int) -> tuple[int, int]:
    """The directed-climax ``(peak, plateau)`` plan indices for a full-length
    prelude (prelude_refactor_plan.md fix B). The register arch climbs across
    the WHOLE journey to a broad apex at the DOORSTEP -- the last pre-lock
    chord, in the dominant -- then dissolves to the base register across the
    lock. The lock (``plateau .. end``) stays at base, so the operator-approved
    low pedal-point liquidation is untouched. Returns ``(peak, plateau)`` =
    ``(last pre-lock index, lock start)``, so the rise spans ``0 .. peak`` (the
    directed build) and the arch is flat at base from ``plateau`` on."""
    assert 0 < lock_len < len(plan), (
        f"lock of {lock_len} steps out of range for a {len(plan)}-step plan"
    )
    lock_start: int = len(plan) - lock_len
    return lock_start - 1, lock_start


def pedal_ramp_anchor(reg: RegisterProfile, i: int, steps: int,
                      ramp: tuple[int, int] | None) -> int | None:
    """The FIGURE's register on the dominant-pedal build, or None off it (the
    arch stands). ``ramp`` = (ramp_steps, height): across the last ``ramp_steps``
    the soprano climbs linearly from its centre to ``+height`` at the doorstep --
    the 846 climax's rising upper voices over the held low pedal. It also breaks
    the ostinato a plain long pedal would loop (each swing re-seats higher, so no
    cell repeats -- the repetition gate would flag a static pedal)."""
    if ramp is None:
        return None
    ramp_steps, height = ramp
    start = steps - ramp_steps
    if i < start:
        return None
    return reg.soprano_anchor + round(height * (i - start) / (ramp_steps - 1))


def render_prelude(
    *,
    plan: tuple[PlanStep, ...],
    head: HeadGesture,
    reg: RegisterProfile,
    base: Fraction,
    voiced: bool = False,
    climax: tuple[int, int] | None = None,
    pedal_ramp: tuple[int, int] | None = None,
    cadence: bool = False,
    bass_climax: bool = False,
    leap_head: HeadGesture | None = None,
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
    and deepens the static held floors into the 846 sustained dyad. ``climax``
    (default None = the symmetric arch, byte-identical) re-points the register
    arch to a single apex at the dominant leg (climax_span); it only ever
    RAISES the figure, so the voicing spine's floors never dip below base.
    ``bass_climax`` (default False = byte-identical; fix A) transfers the interior
    bass DOWN one octave across the climax build (arch.bass_widen_drop), so the
    span WIDENS toward the dominant -- the soprano climbs, the bass descends to
    meet the doorstep pedal (the lock keeps its own low pedal, never doubled).
    ``leap_head`` (default None = byte-identical) is the Rameau pedal_leap low
    carrier: on a dialogue chord led by the LOW voice it rides this wide-leap head
    instead of ``head``, and the follower is forced to the held pedal (dialogue.py)."""
    assert plan, "an empty plan renders nothing -- compile a journey first"
    peak, plateau = (None, None) if climax is None else climax
    spans: tuple[Fraction, ...] = step_spans(plan, head)
    spreads: tuple[Spread, ...] | None = None if not voiced else voice_spreads(
        chords=tuple((pcs, root if pin is None else pin) for pcs, root, pin in
                     (step_chord(ps.step, key_pc=ps.key_pc, mode=ps.mode) for ps in plan)),
        reg=reg, spans=spans, suspends=tuple(ps.suspend for ps in plan),
        floors=tuple(arch_anchor(reg, i, len(plan), peak=peak, plateau=plateau) - reg.ladder_half
                     for i in range(len(plan))))
    st = PeriodThreads.fresh(base)
    events: list[PeriodEvent] = []
    t: Fraction = base
    prev_lead: int | None = None   # the previous chord's last lead/bass pitch: the
    prev_bass: int | None = None   # boundary the ornament entry vetoes against (#0122)
    for i, ps in enumerate(plan):
        if i and (plan[i - 1].lead_high is None) != (ps.lead_high is None):
            st.texture_boundary()
        chord = render_chord(
            i, ps.step, key_pc=ps.key_pc, mode=ps.mode, head=head, reg=reg,
            onset=t, span=spans[i], steps=len(plan), bass_intensity=ps.intensity,
            lead_high=ps.lead_high, follower=ps.intensity, solo=ps.solo, st=st,
            spread=None if spreads is None else spreads[i], fig=ps.figure,
            next_bass_pc=_bass_pc_of(plan[i + 1]) if i + 1 < len(plan) else None,
            climax=climax, figure_anchor=pedal_ramp_anchor(reg, i, len(plan), pedal_ramp),
            prev_bass=prev_bass, prev_lead=prev_lead, leap_head=leap_head)
        if bass_climax:
            chord = _widen_bass(chord, bass_widen_drop(i, len(plan), peak, plateau),
                                floor=reg.bass_anchor - reg.ladder_half)
        events.extend(chord)
        prev_lead, prev_bass = _boundary_pitches(chord, prev_lead, prev_bass)
        t += spans[i]
    if cadence:
        close = cadential_close(reg=reg, key_pc=plan[-1].key_pc, mode=plan[-1].mode, t=t)
        events.extend(close)
        return events, max(e.onset + e.duration for e in close)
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
