"""Assemble one Fortspinnung period: a head's figure ridden around a harmonic
engine's circle, over a second voice (a static bass at an intensity, or the
carrier-swap dialogue), closed on the tonic.

This is the pure planner core (A005: deterministic, no RNG). Output is a flat
event stream ``PeriodEvent(onset, duration, midi, voice)`` -- voice 0 the
high register, voice 1 the low -- realised as absolute MIDI (the figure rides
chord-tone pitch classes, see engine.py). An engine step may pin the bass to a
scale degree (inversions / stepwise lines / pedals, see engine.EngineStep);
``solo_chords`` delays the second voice's entry (the Bach solo opening). The
close is still a single held tonic; the cadence-formula library is Step 5.
"""

import math
from fractions import Fraction

from figuration.fortspinnung.bass import render_bass
from figuration.fortspinnung.dialogue import lead_is_high, render_dialogue_chord
from figuration.fortspinnung.engine import Engine, RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.figure import chord_tone_ladder, ride_figure
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.scale import degree_pc, step_below, triad

_CLOSE_DURATION: Fraction = Fraction(1, 2)  # S1 placeholder tonic (S2: real cadence)


def _arch_anchor(reg: RegisterProfile, i: int, steps: int) -> int:
    """The register anchor for circle position ``i`` of ``steps``: a gentle
    half-sine arch of amplitude ``reg.arch`` about the soprano centre."""
    return reg.soprano_anchor + round(reg.arch * math.sin(math.pi * i / (steps - 1)))


def _follow_target(follow: bool, key_pc: int, mode: str, prev: int | None) -> int | None:
    """The seat target for a chord: on an engine ``follow`` step (and once a seed
    seat exists), the EXACT diatonic step below the previous seat, so the figure
    transposes one true degree down; None otherwise (the seat re-anchors)."""
    return step_below(key_pc, mode, prev) if follow and prev is not None else None


def _static_chord(
    *,
    head: HeadGesture,
    pcs: frozenset[int],
    root: int,
    reg: RegisterProfile,
    anchor: int,
    onset: Fraction,
    span: Fraction,
    bass_intensity: str,
    pin_pc: int | None,
    solo: bool,
    follow_from: int | None,
    pin_from: int | None,
) -> tuple[list[PeriodEvent], int, int | None]:
    """The non-dialogue chord: the soprano runs the figure over a bass at
    ``bass_intensity`` density (the S1/S2 static texture); returns the events,
    the figure's seat, and the bass's seat (each threaded to a ``follow``
    successor; the bass seat is None while solo). ``pin_pc`` is the engine's
    pinned bass pitch class (inversions / stepwise lines / pedals); ``solo``
    drops the bass entirely (the opening flourish); ``follow_from``/``pin_from``
    transpose the seats a diatonic step below the previous chord's (the
    rosalia)."""
    mids, durs = ride_figure(head, pcs, anchor, reg, follow_from=follow_from)
    events: list[PeriodEvent] = []
    t: Fraction = onset
    for m, d in zip(mids, durs):
        events.append(PeriodEvent(t, d, m, 0))
        t += d
    if solo:
        return events, mids[0], None
    bass_events = render_bass(
        intensity=bass_intensity, pcs=pcs, root_pc=root, reg=reg, onset=onset, span=span,
        pin_pc=pin_pc, pin_from=pin_from,
    )
    return events + bass_events, mids[0], bass_events[0].midi


def _close(*, reg: RegisterProfile, key_pc: int, mode: str, t: Fraction) -> list[PeriodEvent]:
    """The period's cadential close: a single held tonic in both voices at
    ``t`` (S1 placeholder; the cadence-formula library is Step 5)."""
    pcs, root = triad(key_pc, mode, 1)
    ladder = chord_tone_ladder(pcs, reg.soprano_anchor, reg.ladder_half)
    top: int = min(ladder, key=lambda m: abs(m - reg.soprano_anchor))
    return [PeriodEvent(t, _CLOSE_DURATION, top, 0),
            PeriodEvent(t, _CLOSE_DURATION, root + reg.bass_base, 1)]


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
    part of each chord."""
    assert 0 <= solo_chords < len(engine.circle), (
        f"solo_chords must leave the second voice at least one chord: "
        f"need 0 <= solo_chords < {len(engine.circle)}, got {solo_chords}"
    )
    span: Fraction = sum(head.rhythm, Fraction(0))  # the figure tiles one chord
    events: list[PeriodEvent] = []
    t: Fraction = base
    steps: int = len(engine.circle)
    prev_foll: int | None = None   # follower/lead pitch threaded across a lead-stretch
    prev_lead: int | None = None
    prev_high: bool | None = None
    prev_seat: int | None = None   # the figure's seat, threaded to engine follow steps
    prev_low: int | None = None    # the low part's pinned seat; survives carrier swaps
    for i, step in enumerate(engine.circle):
        anchor: int = _arch_anchor(reg, i, steps)
        pcs, root = triad(key_pc, mode, step.degree)
        pin: int | None = None if step.bass is None else degree_pc(key_pc, mode, step.bass)
        if chords_per_lead is None:
            chord_events, prev_seat, low = _static_chord(
                head=head, pcs=pcs, root=root, reg=reg, anchor=anchor,
                onset=t, span=span, bass_intensity=bass_intensity,
                pin_pc=pin, solo=i < solo_chords,
                follow_from=_follow_target(step.follow, key_pc, mode, prev_seat),
                pin_from=_follow_target(step.follow, key_pc, mode, prev_low),
            )
        else:
            high: bool = lead_is_high(i, chords_per_lead)
            if high != prev_high:  # a swap starts a new stretch; the answer restarts
                prev_foll, prev_lead, prev_seat = None, None, None
            chord_events, prev_foll, prev_lead, prev_seat, low = render_dialogue_chord(
                head=head, pcs=pcs, reg=reg, onset=t, span=span, high_anchor=anchor,
                is_high_lead=high, follower=follower, prev_foll=prev_foll, prev_lead=prev_lead,
                pin_pc=pin, solo=i < solo_chords,
                follow_from=_follow_target(step.follow, key_pc, mode, prev_seat),
                pin_from=_follow_target(step.follow, key_pc, mode, prev_low),
            )
            prev_high = high
        prev_low = prev_low if low is None else low
        events.extend(chord_events)
        t += span
    events.extend(_close(reg=reg, key_pc=key_pc, mode=mode, t=t))
    return events, t + _CLOSE_DURATION
