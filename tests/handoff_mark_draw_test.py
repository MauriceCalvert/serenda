"""planner.handoff_mark_draw: the trio's `entry` marks drawn from its formation's shares (T1d.2e, ruling (B)).

MUST REJECT: a formation with no `entry` share drawing a mark or a rest; a drawn rest anywhere but the incoming owner's
beat before its turn; the same seed drawing differently twice; a mark on the first turn (it hands nothing over).
"""
from dataclasses import replace
from fractions import Fraction

from common.domain_owner_schedule import of_bars
from common.formation_load import load_formation
from planner.handoff_mark_draw import draw_entry_rests
from tracer import NULL_TRACER

_SCHEDULE = of_bars(first_bar=1, owners=[0, 0, 1, 1, 2, 2, 0, 0], causes=["entry"] * 8)
_TRIO = load_formation("trio_sonata")


def check_no_entry_share_draws_nothing() -> None:
    plain = replace(_TRIO, handoff_marks=())
    assert draw_entry_rests(schedule=_SCHEDULE, formation=plain, seed=3, metre=(4, 4), tracer=NULL_TRACER) == (
        _SCHEDULE, ())


def check_a_drawn_entry_rests_the_incoming_owner_the_beat_before_its_turn() -> None:
    always = replace(_TRIO, handoff_marks=(("entry", 0.99),))
    schedule, rests = draw_entry_rests(schedule=_SCHEDULE, formation=always, seed=3, metre=(4, 4), tracer=NULL_TRACER)
    assert not schedule.turns[0].mark and all("entry" in t.mark for t in schedule.turns[1:])
    assert [(r.part, r.start, r.end) for r in rests] == [
        (t.owner, (t.start - 1) * Fraction(1) - Fraction(1, 4), (t.start - 1) * Fraction(1)) for t in schedule.turns[1:]]


def check_the_draw_is_deterministic_per_seed() -> None:
    def draw(seed: int) -> tuple:
        return draw_entry_rests(schedule=_SCHEDULE, formation=replace(_TRIO, handoff_marks=(("entry", 0.5),)),
                                seed=seed, metre=(4, 4), tracer=NULL_TRACER)
    assert draw(11) == draw(11)
    assert len({draw(s)[1] for s in range(12)}) > 1, "a 0.5 share must vary with the seed"
