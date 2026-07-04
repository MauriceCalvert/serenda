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

from figuration.fortspinnung.engine import Engine, RegisterProfile
from figuration.fortspinnung.figure import ride_figure
from figuration.fortspinnung.arch import arch_anchor
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.period import follow_target
from figuration.fortspinnung.scale import chord_pcs

_BAR: Fraction = Fraction(1)      # the gate reads exactly the first bar of the spin
DISTINCT_FLOOR: int = 10          # fewer distinct bar-1 pitches = a static bouncer
TURNS_FLOOR: int = 5              # fewer direction changes = a predictable sweep


class WalkMetrics(NamedTuple):
    """The bar-1 walk's measures: its range (distinct pitches), its intricacy
    (direction changes), and whether any note re-strikes its predecessor."""

    distinct: int
    direction_changes: int
    immediate_repeat: bool


def walk_metrics(
    *, head: HeadGesture, key: Key, engine: Engine, reg: RegisterProfile,
) -> WalkMetrics:
    """Ride ``head`` over ``engine``'s chords across the first bar in ``key``
    (the engine's own rider and anchors -- the score equals the render) and
    measure the walk over the notes sounding before the bar line."""
    span: Fraction = sum(head.rhythm, Fraction(0))
    mids: list[int] = []
    seat: int | None = None
    i: int = 0
    while i * span < _BAR:
        step = engine.circle[i]
        pcs, _ = chord_pcs(key.pc, key.mode, step.degree, seventh=step.seventh)
        chord_mids, durs = ride_figure(
            head, pcs, arch_anchor(reg, i, len(engine.circle)), reg,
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
    )


def passes_gate(m: WalkMetrics) -> bool:
    """The settled gate: both floors AND no re-struck note. A floor removes a
    failure mode; clearing it is binary -- do not rank above it."""
    return (m.distinct >= DISTINCT_FLOOR
            and m.direction_changes >= TURNS_FLOOR
            and not m.immediate_repeat)


def good_keys(
    *, head: HeadGesture, keys: tuple[Key, ...], engine: Engine, reg: RegisterProfile,
) -> tuple[Key, ...]:
    """The subset of ``keys`` this head sings in (usable, per-head -- section
    10's verdict: pick the head AND a key it likes, together)."""
    return tuple(k for k in keys
                 if passes_gate(walk_metrics(head=head, key=k, engine=engine, reg=reg)))
