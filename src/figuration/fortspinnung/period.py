"""Assemble one Fortspinnung period: a head's figure ridden around a harmonic
engine's circle, over a second voice (a static bass at an intensity, or the
carrier-swap dialogue), closed on the tonic.

This is the pure planner core (A005: deterministic, no RNG). Output is a flat
event stream ``PeriodEvent(onset, duration, midi, voice)`` -- voice 0 the
high register, voice 1 the low -- realised as absolute MIDI (the figure rides
chord-tone pitch classes, see engine.py). An engine step may pin the bass to a
scale degree (inversions / stepwise lines / pedals, see engine.EngineStep);
``solo_chords`` delays the second voice's entry (the Bach solo opening).
``render_period``'s close is the S1 placeholder held tonic (byte-pinned);
the planner path (prelude.py) closes with ``close_pac`` after its doorstep
lock instead.
"""

from dataclasses import dataclass
from fractions import Fraction

from figuration.fortspinnung.arch import arch_anchor
from figuration.fortspinnung.bass import pedal_octave
from figuration.fortspinnung.bass_engines import render_accompaniment
from figuration.fortspinnung.dialogue import lead_is_high, render_dialogue_chord
from figuration.fortspinnung.engine import Engine, EngineStep, RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.figure import chord_tone_ladder, ride_figure, seat_on_pc
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.scale import chord_pcs, degree_pc, step_below, triad
from figuration.fortspinnung.slot_figure import CLASSIC, StepFigure, ride_slots
from figuration.fortspinnung.voicing import Spread

CLOSE_DURATION: Fraction = Fraction(1, 2)   # S1 placeholder tonic / the planner's PAC hold


def follow_target(follow: bool, key_pc: int, mode: str, prev: int | None) -> int | None:
    """The seat target for a chord: on an engine ``follow`` step (and once a seed
    seat exists), the EXACT diatonic step below the previous seat, so the figure
    transposes one true degree down; None otherwise (the seat re-anchors)."""
    return step_below(key_pc, mode, prev) if follow and prev is not None else None


def step_chord(
    step: EngineStep, *, key_pc: int, mode: str,
) -> tuple[frozenset[int], int, int | None]:
    """The chord a circle step sounds in ``(key_pc, mode)``: its pitch
    classes, root pc, and pinned-bass pc (None when the bass is free). The
    ONE derivation both the per-chord renderer and the voicing spine use."""
    pcs, root = chord_pcs(key_pc, mode, step.degree, seventh=step.seventh)
    pin: int | None = None if step.bass is None else degree_pc(key_pc, mode, step.bass)
    return pcs, root, pin


def _static_chord(
    *,
    mids: list[int],
    durs: list[Fraction],
    pcs: frozenset[int],
    root: int,
    reg: RegisterProfile,
    onset: Fraction,
    span: Fraction,
    bass_intensity: str,
    key_pc: int,
    mode: str,
    next_bass_pc: int | None,
    prev_walk: int | None,
    pin_pc: int | None,
    solo: bool,
    pin_from: int | None,
    held_octave: int,
    spread: Spread | None,
) -> tuple[list[PeriodEvent], int, int | None, int | None]:
    """The non-dialogue chord: the lead line ``(mids, durs)`` -- ridden by the
    CALLER's chosen rider (classic ladder walk or the metric-slot model) --
    over a low voice at ``bass_intensity`` (a classic density, or a #0121
    accompaniment engine -- walking/pulse/ornament, see bass_engines.py);
    returns the events, the figure's seat, the bass's seat and the walking
    line's end pitch (each threaded onward; the bass seat is None while
    solo). ``pin_pc`` is the engine's pinned bass pitch class; ``solo`` drops
    the bass entirely; ``pin_from`` transposes the bass seat a diatonic step
    below the previous chord's (the rosalia); ``held_octave`` oscillates a
    held pedal by the octave per bar; ``spread`` (the voicing spine) deepens
    a held floor into the 846 dyad; ``next_bass_pc``/``prev_walk`` aim and
    thread the walking line."""
    events: list[PeriodEvent] = []
    t: Fraction = onset
    for m, d in zip(mids, durs):
        events.append(PeriodEvent(t, d, m, 0))
        t += d
    if solo:
        return events, mids[0], None, None
    bass_events, walk_end = render_accompaniment(
        intensity=bass_intensity, pcs=pcs, root_pc=root, reg=reg, onset=onset, span=span,
        key_pc=key_pc, mode=mode, next_bass_pc=next_bass_pc, prev_walk=prev_walk,
        lead_mids=mids, lead_durs=durs,
        pin_pc=pin_pc, pin_from=pin_from, held_octave=held_octave, spread=spread,
    )
    return events + bass_events, mids[0], bass_events[0].midi, walk_end


def close_tonic(*, reg: RegisterProfile, key_pc: int, mode: str, t: Fraction) -> list[PeriodEvent]:
    """A single held tonic in both voices at ``t``: the period's S1 placeholder
    close, and the planner's PAC arrival after the doorstep lock (the lock's
    final V7 resolves onto this -- prelude_planner_design.md section 4f)."""
    pcs, root = triad(key_pc, mode, 1)
    ladder = chord_tone_ladder(pcs, reg.soprano_anchor, reg.ladder_half)
    top: int = min(ladder, key=lambda m: abs(m - reg.soprano_anchor))
    return [PeriodEvent(t, CLOSE_DURATION, top, 0),
            PeriodEvent(t, CLOSE_DURATION, root + reg.bass_base, 1)]


def close_pac(*, reg: RegisterProfile, key_pc: int, mode: str, t: Fraction) -> list[PeriodEvent]:
    """The planner's PERFECT arrival (prelude_planner_design.md section 4f):
    the held tonic chord with the soprano ON THE TONIC pitch class (the rung
    nearest the anchor). ``close_tonic``'s nearest-anchor rung may land on the
    fifth -- an imperfect arrival; it stays as-is because the S1 golden pins
    it. The lock's final V7 resolving onto this is the piece's single PAC."""
    pcs, root = triad(key_pc, mode, 1)
    ladder = chord_tone_ladder(pcs, reg.soprano_anchor, reg.ladder_half)
    top: int = ladder[seat_on_pc(ladder, key_pc, reg.soprano_anchor)]
    return [PeriodEvent(t, CLOSE_DURATION, top, 0),
            PeriodEvent(t, CLOSE_DURATION, root + reg.bass_base, 1)]


_CADENCE_ATTACK: Fraction = Fraction(1, 8)   # the two short pre-cadential chords (ta-da)
_CADENCE_ARRIVAL: Fraction = Fraction(1)     # the long, weighty tonic (DAAH)


def _octave_near(pc: int, anchor: int) -> int:
    """The pitch of pitch-class ``pc`` in the octave nearest ``anchor``."""
    base: int = anchor - anchor % 12 + pc
    return min((base - 12, base, base + 12), key=lambda m: abs(m - anchor))


def cadential_close(*, reg: RegisterProfile, key_pc: int, mode: str, t: Fraction) -> list[PeriodEvent]:
    """The figure-breaking cadence flourish (plan fix D, the BWV 939/846 close;
    operator 2026-07-04 'we need a ta-da-DAAH'). The perpetual figure STOPS and
    the piece cadences in block chords: a cadential six-four (TA) and a dominant
    seventh with its leading tone (DA), both over the still-held low dominant,
    resolving onto a FULL, long tonic spread (DAAH) where the pedal bass finally
    drops from 5 to 1. The soprano falls 3-2-1 over it. Replaces the bare
    two-note ``close_pac`` after a dominant-pedal build."""
    a: int = reg.soprano_anchor
    dom_bass: int = degree_pc(key_pc, mode, 5) + reg.bass_base   # the held dominant, low (the pedal)
    ta_t: Fraction = t
    da_t: Fraction = t + _CADENCE_ATTACK
    daah_t: Fraction = da_t + _CADENCE_ATTACK
    return [
        # TA -- cadential six-four over the dominant bass, soprano on 3
        PeriodEvent(ta_t, _CADENCE_ATTACK, _octave_near(degree_pc(key_pc, mode, 3), a), 0),
        PeriodEvent(ta_t, _CADENCE_ATTACK, dom_bass, 1),
        PeriodEvent(ta_t, _CADENCE_ATTACK, _octave_near(degree_pc(key_pc, mode, 1), a - 12), 1),
        # DA -- dominant seventh, the leading tone leaning in, soprano on 2
        PeriodEvent(da_t, _CADENCE_ATTACK, _octave_near(degree_pc(key_pc, mode, 2), a), 0),
        PeriodEvent(da_t, _CADENCE_ATTACK, dom_bass, 1),
        PeriodEvent(da_t, _CADENCE_ATTACK, _octave_near(degree_pc(key_pc, mode, 7), a - 12), 1),
        # DAAH -- the full tonic spread, held long, bass resolved to the tonic
        PeriodEvent(daah_t, _CADENCE_ARRIVAL, _octave_near(key_pc, a), 0),
        PeriodEvent(daah_t, _CADENCE_ARRIVAL, key_pc + reg.bass_base, 1),
        PeriodEvent(daah_t, _CADENCE_ARRIVAL, _octave_near(degree_pc(key_pc, mode, 3), a - 12), 1),
        PeriodEvent(daah_t, _CADENCE_ARRIVAL, _octave_near(degree_pc(key_pc, mode, 5), a - 12), 1),
    ]


@dataclass  # L022-exempt: a mutable per-period scratch accumulator, threaded chord to chord
class PeriodThreads:
    """The mutable per-chord state threaded across a period's circle: the dialogue
    answer's (follower, lead) pitches and lead-stretch flags, the figure/bass seats
    a ``follow`` step transposes from, and the held-pedal octave oscillation (the
    octave lift and the onset it began; see bass.pedal_octave)."""

    octave_since: Fraction
    prev_foll: int | None = None
    prev_lead: int | None = None
    prev_high: bool | None = None
    prev_seat: int | None = None   # the figure's seat, threaded to engine follow steps
    prev_low: int | None = None    # the low part's pinned seat; survives carrier swaps
    prev_bass_pc: int | None = None  # the previous chord's held-bass pc (pedal detection)
    octave: int = 0                  # the held pedal's current octave shift (0 / +-12)
    prev_walk: int | None = None     # the walking line's last pitch (bass_engines)


def render_chord(
    i: int, step: EngineStep, *, key_pc: int, mode: str, head: HeadGesture,
    reg: RegisterProfile, onset: Fraction, span: Fraction, steps: int,
    bass_intensity: str, lead_high: bool | None, follower: str,
    solo: bool, st: PeriodThreads, spread: Spread | None = None,
    fig: StepFigure = CLASSIC, next_bass_pc: int | None = None,
    climax: tuple[int, int] | None = None, figure_anchor: int | None = None,
) -> list[PeriodEvent]:
    """Render circle chord ``i`` at ``onset``, mutating the threaded state ``st``;
    returns the chord's events. STATIC (``lead_high`` None): the soprano runs
    the figure over a bass at ``bass_intensity`` (a held pedal oscillates octaves,
    see bass.pedal_octave). DIALOGUE (``lead_high`` set): the carrier-swap trade with
    that voice leading -- the swap schedule is the CALLER's policy (piece-global
    in render_period, leg-local in the planner's texture map). ``solo`` renders
    the lead alone (the opening flourish / the liquidation tail). ``spread``
    (the voicing spine; None = the bare-root S1 behaviour, byte-identical)
    deepens a static held floor into the 846 dyad. ``fig`` picks the lead's
    rider: CLASSIC (default, byte-identical) = the running-16th chord-ladder
    walk; slots = the metric-slot magnitude-respecting model (STATIC only --
    the dialogue answer machinery rides the classic surface). ``figure_anchor``
    (default None = the register arch) overrides the FIGURE's register only --
    the dominant-pedal build climbs the soprano over the held low pedal (the
    846 climax); the bass and the voicing spine's floor stay put."""
    peak, plateau = (None, None) if climax is None else climax
    anchor: int = (arch_anchor(reg, i, steps, peak=peak, plateau=plateau)
                   if figure_anchor is None else figure_anchor)
    pcs, root, pin = step_chord(step, key_pc=key_pc, mode=mode)
    this_bass_pc: int = root if pin is None else pin
    if lead_high is None:
        if not solo:
            st.octave, st.octave_since = pedal_octave(
                this_bass_pc, st.prev_bass_pc, onset, span, st.octave, st.octave_since, reg)
        if fig.slots:
            mids, durs = ride_slots(head, key_pc=key_pc, mode=mode, pcs=pcs,
                                    anchor=anchor, reg=reg, fig=fig)
        else:
            mids, durs = ride_figure(
                head, pcs, anchor, reg,
                follow_from=follow_target(step.follow, key_pc, mode, st.prev_seat))
        chord_events, st.prev_seat, low, st.prev_walk = _static_chord(
            mids=mids, durs=durs, pcs=pcs, root=root, reg=reg, onset=onset, span=span,
            bass_intensity=bass_intensity, key_pc=key_pc, mode=mode,
            next_bass_pc=next_bass_pc, prev_walk=st.prev_walk, pin_pc=pin, solo=solo,
            pin_from=follow_target(step.follow, key_pc, mode, st.prev_low),
            held_octave=0 if solo else st.octave, spread=spread,
        )
        st.prev_bass_pc = None if solo else this_bass_pc
    else:
        assert not fig.slots, (
            "slot figures are static-texture only -- a dialogue chord rides "
            "the classic 16th surface (the answer machinery expects it)"
        )
        if lead_high != st.prev_high:  # a swap starts a new stretch; the answer restarts
            st.prev_foll, st.prev_lead, st.prev_seat = None, None, None
        chord_events, st.prev_foll, st.prev_lead, st.prev_seat, low = render_dialogue_chord(
            head=head, pcs=pcs, reg=reg, onset=onset, span=span, high_anchor=anchor,
            is_high_lead=lead_high, follower=follower, prev_foll=st.prev_foll,
            prev_lead=st.prev_lead, pin_pc=pin, solo=solo,
            follow_from=follow_target(step.follow, key_pc, mode, st.prev_seat),
            pin_from=follow_target(step.follow, key_pc, mode, st.prev_low),
        )
        st.prev_high = lead_high
        st.prev_bass_pc = None  # the dialogue's low voice moves; no held pedal to oscillate
    st.prev_low = st.prev_low if low is None else low
    return chord_events


def render_period(
    *,
    engine: Engine,
    key_pc: int,
    mode: str,
    head: HeadGesture,
    reg: RegisterProfile,
    base: Fraction,
    bass_intensity: str = "held",
    chords_per_lead: int | None = None,
    follower: str = "held",
    solo_chords: int = 0,
    repeats: int = 1,
) -> tuple[list[PeriodEvent], Fraction]:
    """One period starting at whole-note offset ``base``; returns its events and
    the offset just past its close.

    STATIC (``chords_per_lead`` is None): the soprano runs the figure over a bass
    at ``bass_intensity`` density (``held`` = the S1 sustained root, byte-identical).
    DIALOGUE (``chords_per_lead`` set): the running figure MIGRATES between the two
    registers roughly every ``chords_per_lead`` chords, the idle register playing
    ``follower`` intensity. Counted in CHORDS (not bars) on purpose -- the swap
    lands mid-bar (the chord span is 5/16, not a bar), which is what keeps the
    trade interesting; pick a value that gives ~a bar of lead (operator ruling
    2026-07-02). See dialogue.render_dialogue_chord.

    ``solo_chords`` keeps the second voice tacet for the first N chords -- the
    Bach opening: the lead states the flourish alone, the partner enters after
    (operator observation 2026-07-02). 0 (default) is byte-identical. An
    engine step's pinned bass (stepwise lines / pedals) binds the low-register
    part of each chord.

    ``repeats`` spins the engine's circle N times before the single cadential
    close -- the Fortspinnung: the harmony keeps turning, so the arrival falls
    once per N circles instead of every circle (operator ruling 2026-07-02:
    "cadences too frequent -- halve them"). 1 (default) is byte-identical; the
    arch, solo opening and carrier-swap all span the whole repeated length."""
    assert 0 <= solo_chords < len(engine.circle), (
        f"solo_chords must leave the second voice at least one chord: "
        f"need 0 <= solo_chords < {len(engine.circle)}, got {solo_chords}"
    )
    assert repeats >= 1, f"repeats must be >= 1 (one turn of the circle), got {repeats}"
    span: Fraction = sum(head.rhythm, Fraction(0))  # the figure tiles one chord
    events: list[PeriodEvent] = []
    t: Fraction = base
    circle_steps: tuple = engine.circle * repeats  # spin the wheel `repeats` times, cadence once
    steps: int = len(circle_steps)
    st = PeriodThreads(octave_since=base)
    for i, step in enumerate(circle_steps):
        events.extend(render_chord(
            i, step, key_pc=key_pc, mode=mode, head=head, reg=reg, onset=t, span=span,
            steps=steps, bass_intensity=bass_intensity,
            lead_high=None if chords_per_lead is None else lead_is_high(i, chords_per_lead),
            follower=follower, solo=i < solo_chords, st=st))
        t += span
    events.extend(close_tonic(reg=reg, key_pc=key_pc, mode=mode, t=t))
    return events, t + CLOSE_DURATION
