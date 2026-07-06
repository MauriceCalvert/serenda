"""The head-fitness gate (prelude_planner_design.md section 10, settled recipe).

Two orthogonal faults kill a head: STATIC (the walk keeps returning home --
the bouncer) and PREDICTABLE (a smooth mechanical sweep). Their measures are
independent floors, ANDed -- never multiplied (a product lets one axis trade
against the other and binned a proven singer), and never maximised (the peak
is a metronomic zigzag; the score is a floor, not a target). The metric rides
the engine's own figure-rider over the circle's first bar, so the score IS
what gets rendered. Keys are per-head: a head carries the set of keys it
sings in (robustness excludes the best heads and forces uniformity).
"""

from fractions import Fraction
from typing import NamedTuple

from figuration.fortspinnung.engine_library import Engine, RegisterProfile
from figuration.fortspinnung.figure import ride_figure
from figuration.fortspinnung.arch import arch_anchor
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.period import follow_target
from figuration.fortspinnung.scale import chord_pcs
from figuration.fortspinnung.slot_figure import CLASSIC, StepFigure, ride_slots

_BAR: Fraction = Fraction(1)      # the gate reads exactly the first bar of the spin
DISTINCT_FLOOR: int = 10          # fewer distinct bar-1 pitches = a static bouncer
TURNS_FLOOR: int = 5              # fewer direction changes = a predictable sweep


class WalkMetrics(NamedTuple):
    """The bar-1 walk's measures: its range (distinct pitches), its intricacy
    (direction changes), whether any note re-strikes its predecessor, and its
    top pitch (the tessitura-band gate reads ``top - soprano_anchor``)."""

    distinct: int
    direction_changes: int
    immediate_repeat: bool
    top: int


def walk_metrics(
    *, head: HeadGesture, key: Key, engine: Engine, reg: RegisterProfile,
    fig: StepFigure = CLASSIC,
) -> WalkMetrics:
    """Ride ``head`` over ``engine``'s chords across the first bar in ``key``
    (the engine's own rider and anchors -- the score equals the render) and
    measure the walk over the notes sounding before the bar line. ``fig`` picks
    the rider, matching how the form renders the head: CLASSIC (default) is the
    magnitude-collapsing chord-ladder walk (with the engine's follow-step seat
    continuity); a slot figure is the magnitude-respecting model at the form's
    gain (re-seated per chord to the nearest chord tone -- exactly render_chord's
    static-slots branch, which threads no seat), so a leaping head is judged the
    way the slot rider will sound it (finding #0125)."""
    span: Fraction = sum(head.rhythm, Fraction(0))
    mids: list[int] = []
    seat: int | None = None
    i: int = 0
    while i * span < _BAR:
        step = engine.circle[i]
        pcs, _ = chord_pcs(key.pc, key.mode, step.degree, seventh=step.seventh)
        anchor: int = arch_anchor(reg, i, len(engine.circle))
        if fig.slots:
            chord_mids, durs = ride_slots(head, key_pc=key.pc, mode=key.mode, pcs=pcs,
                                          anchor=anchor, reg=reg, fig=fig)
        else:
            chord_mids, durs = ride_figure(
                head, pcs, anchor, reg,
                follow_from=follow_target(step.follow, key.pc, key.mode, seat),
            )
        seat = chord_mids[0]
        onset: Fraction = i * span
        for m, d in zip(chord_mids, durs):
            if onset < _BAR:
                mids.append(m)
            onset += d
        i += 1
    deltas: list[int] = [b - a for a, b in zip(mids, mids[1:])]
    signs: list[int] = [(d > 0) - (d < 0) for d in deltas if d != 0]
    turns: int = sum(1 for a, b in zip(signs, signs[1:]) if a != b)
    return WalkMetrics(
        distinct=len(set(mids)),
        direction_changes=turns,
        immediate_repeat=any(d == 0 for d in deltas),
        top=max(mids),
    )


def passes_gate(m: WalkMetrics, distinct_floor: int = DISTINCT_FLOOR) -> bool:
    """The settled gate: both floors AND no re-struck note. A floor removes a
    failure mode; clearing it is binary -- do not rank above it.

    ``distinct_floor`` (default the global floor) lets a form that carries a
    density band (PreludeForm.head_distinct_band) supply its own calibrated
    lower bound: the 2026-07-06 "best we've done" verdict landed on a CALM
    head (distinct 8) the global floor of 10 excluded, while real BWV 846's
    opening bar has only 5 distinct pitches -- busy-ness above the reference
    reads as harsh. Unbanded forms keep the global floor unchanged."""
    return (m.distinct >= distinct_floor
            and m.direction_changes >= TURNS_FLOOR
            and not m.immediate_repeat)


def moves(m: WalkMetrics) -> bool:
    """The relaxed floor for a NARROWER rider -- a contracted leg (the classic
    surface of a mixed form's dialogue legs). The line need NOT be wide (the
    distinct floor is dropped: 'staying narrow is fine' -- operator 2026-07-04),
    but it MUST move: turn enough and never re-strike a pitch. This is what stops
    a wide-under-slots head that COLLAPSES to a one-pitch tremolo under the
    classic rider (kopf_leap_mixed_G opened G x6). The widest rider still gets
    the full gate (passes_gate); a narrower rider only has to not stall."""
    return m.direction_changes >= TURNS_FLOOR and not m.immediate_repeat


def good_keys(
    *, head: HeadGesture, keys: tuple[Key, ...], engine: Engine, reg: RegisterProfile,
    fig: StepFigure = CLASSIC,
) -> tuple[Key, ...]:
    """The subset of ``keys`` this head sings in (usable, per-head -- section
    10's verdict: pick the head AND a key it likes, together), judged under
    ``fig`` (the form's head rider)."""
    return tuple(k for k in keys
                 if passes_gate(walk_metrics(head=head, key=k, engine=engine, reg=reg, fig=fig)))
