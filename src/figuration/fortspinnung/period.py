"""Assemble one Fortspinnung period: a head's figure ridden around a harmonic
engine's circle, over a bare root bass, closed on the tonic.

This is the pure planner core (A005: deterministic, no RNG). Output is a flat
event stream ``PeriodEvent(onset, duration, midi, voice)`` -- voice 0 the
figure, voice 1 the bass -- realised as absolute MIDI (the figure rides
chord-tone pitch classes, see engine.py). S1 closes on a single held tonic; the
cadence-formula library is S2, and a moving bass is S2/S3.
"""

import math
from fractions import Fraction

from figuration.fortspinnung.bass import render_bass
from figuration.fortspinnung.dialogue import lead_is_high, render_dialogue_chord
from figuration.fortspinnung.engine import Engine, RegisterProfile, triad
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.figure import chord_tone_ladder, ride_figure
from figuration.fortspinnung.heads import HeadGesture

_CLOSE_DURATION: Fraction = Fraction(1, 2)  # S1 placeholder tonic (S2: real cadence)


def _arch_anchor(reg: RegisterProfile, i: int, steps: int) -> int:
    """The register anchor for circle position ``i`` of ``steps``: a gentle
    half-sine arch of amplitude ``reg.arch`` about the soprano centre."""
    return reg.soprano_anchor + round(reg.arch * math.sin(math.pi * i / (steps - 1)))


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
    2026-07-02). See dialogue.render_dialogue_chord."""
    span: Fraction = sum(head.rhythm, Fraction(0))  # the figure tiles one chord
    events: list[PeriodEvent] = []
    t: Fraction = base
    steps: int = len(engine.circle)
    for i, degree in enumerate(engine.circle):
        anchor: int = _arch_anchor(reg, i, steps)
        pcs, root = triad(key_pc, mode, degree)
        if chords_per_lead is None:
            mids, durs = ride_figure(head, pcs, anchor, reg)
            ft: Fraction = t
            for m, d in zip(mids, durs):
                events.append(PeriodEvent(ft, d, m, 0))
                ft += d
            events.extend(render_bass(
                intensity=bass_intensity, pcs=pcs, root_pc=root, reg=reg, onset=t, span=span,
            ))
        else:
            events.extend(render_dialogue_chord(
                head=head, pcs=pcs, reg=reg, onset=t, span=span, high_anchor=anchor,
                is_high_lead=lead_is_high(i, chords_per_lead), follower=follower,
            ))
        t += span
    pcs, root = triad(key_pc, mode, 1)
    ladder = chord_tone_ladder(pcs, reg.soprano_anchor, reg.ladder_half)
    top: int = min(ladder, key=lambda m: abs(m - reg.soprano_anchor))
    events.append(PeriodEvent(t, _CLOSE_DURATION, top, 0))
    events.append(PeriodEvent(t, _CLOSE_DURATION, root + reg.bass_base, 1))  # held tonic (S5: cadence)
    return events, t + _CLOSE_DURATION
