"""The full-length prelude composer (docs/Tier3_Design/prelude_planner_design.md,
the recipe at piece scale). The load-bearing invariant the operator asked for --
"no cadences except the PAC" -- is that home is tonicised exactly ONCE, at the
final arrival: the tour ends on the dominant and the lock supplies the single
home return. Falsifiable: a journey that returned home mid-piece would show an
interior root-position home tonic; a copied-not-gated head would fail the gate."""

from fractions import Fraction

from figuration.fortspinnung.engine_library import load_engine, load_register
from figuration.fortspinnung.full_prelude import (
    compose_full_prelude,
    gated_head,
    grand_journey,
)
from figuration.fortspinnung.head_gate import good_keys
from figuration.fortspinnung.keys import Key, dominant_pc
from figuration.fortspinnung.plan_data import load_ending_lock

_HOME = Key(0, "major")


def check_full_prelude_arrives_home_exactly_once() -> None:
    """Home is a root-position tonic ONLY in the opening leg and the PAC -- never
    an interior arrival (the operator's "no cadence but the PAC"). The tour ends
    on the dominant, the lock sits in home, and the final held chord is the home
    tonic in both voices."""
    events, plan, head, end = compose_full_prelude(home=_HOME, notes=7, repeats=3)
    lock_len = len(load_ending_lock())
    body = plan[:-lock_len]                # exclude the lock steps
    leg0 = 0
    while leg0 < len(body) and (body[leg0].key_pc, body[leg0].mode) == (0, "major"):
        leg0 += 1
    interior_home_tonic = [i for i, ps in enumerate(body[leg0:], leg0)
                           if ps.key_pc == 0 and ps.step.degree == 1 and ps.step.bass is None]
    assert not interior_home_tonic, f"interior home arrival(s) at {interior_home_tonic}"
    assert all(ps.key_pc == 0 for ps in plan[-lock_len:]), "the lock must sit in home"
    tail = sorted(events, key=lambda e: e.onset)[-2:]
    assert {e.voice for e in tail} == {0, 1} and {e.midi % 12 for e in tail} == {0}, (
        f"the piece must end on the home tonic in both voices, got {tail}"
    )
    assert all(e.duration >= Fraction(1, 2) for e in tail), "the PAC must be held"


def check_full_prelude_tour_ends_on_dominant_and_modulates() -> None:
    """The grand journey ends on the dominant and visits >= 4 distinct keys; the
    chosen head sings (clears the gate) in every tour key AND home."""
    tour = grand_journey(_HOME)
    assert tour[-1].pc == dominant_pc(_HOME), f"the tour must end on the dominant, got {tour}"
    assert len({(k.pc, k.mode) for k in (*tour, _HOME)}) >= 4, "the tour must modulate widely"
    head = gated_head(journey=(*tour, _HOME), notes=7)
    keys = tuple(dict.fromkeys((*tour, _HOME)))
    assert good_keys(head=head, keys=keys, engine=load_engine("descending_fifths"),
                     reg=load_register("low")) == keys, (
        "the chosen head must sing across every key the piece touches"
    )


def check_full_prelude_is_deterministic() -> None:
    """A005: same inputs -> identical event stream (no RNG anywhere)."""
    a, _, _, _ = compose_full_prelude(home=_HOME, notes=7, repeats=3)
    b, _, _, _ = compose_full_prelude(home=_HOME, notes=7, repeats=3)
    assert a == b, "the full-length composer is not deterministic"


def check_full_prelude_never_crosses_voices() -> None:
    """Negative-musical: at every simultaneously-sounding moment the high voice
    stays at or above the low voice -- a crossed pair is a fault."""
    events, plan, head, _ = compose_full_prelude(home=_HOME, notes=5, repeats=2)
    hi = sorted((e.onset, e.onset + e.duration, e.midi) for e in events if e.voice == 0)
    lo = sorted((e.onset, e.onset + e.duration, e.midi) for e in events if e.voice == 1)

    def at(notes: list, when: Fraction) -> int | None:
        return next((m for on, off, m in notes if on <= when < off), None)

    span = sum(head.rhythm, Fraction(0))
    end = max(e.onset + e.duration for e in events)
    k = 0
    while k * Fraction(1, 16) < end:
        t = k * Fraction(1, 16)
        a, b = at(hi, t), at(lo, t)
        assert a is None or b is None or a >= b, f"voice crossing at {t}: high {a} < low {b}"
        k += 1
