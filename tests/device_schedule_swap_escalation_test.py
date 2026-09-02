"""The carrier-swap ESCALATION: the exchange period halves once, at the piece's intensification.

The corpus states it twice. The two_voice lens of inventions_analysis/opening_dossier.md: the
exchange period is the piece's structural clock -- a half-bar in 3 of the fifteen inventions, one
bar in 1, two bars in 6, four bars in 3 -- and "halving that period is the standard, and often the
only, structural escalation, applied exactly where the sequence needs driving". The form dossier's
section grammar puts that intensification (the PRESS) at 55-75% of the span.

Without it, a mined 33-bar ground device at a fixed two-bar period is seventeen identical
exchanges -- a metronomic relay, which is what the mined span lengths first exposed.
"""
from fractions import Fraction

from common.domain import GestureCell
from device_schedule.device_schedule_device_isa import realise_device
from device_schedule.device_schedule_grammar_recipes import load_recipes

# A piece frame wide enough for a long ground block. The shipped 0.65 puts the press at b26.
_TOTAL: int = 40


def _cell() -> GestureCell:
    return GestureCell(intervals=(2, -3), durations=(Fraction(1, 16),) * 3)


def _progression(bars: int) -> tuple[int, ...]:
    return tuple((1, 4, 5, 6, 2)[i % 5] for i in range(bars))


def check_the_swap_period_halves_once_at_the_piece_intensification():
    """The corpus's one structural escalation: the exchange period is the piece's clock and it
    HALVES, once, where the sequence needs driving (opening_dossier two_voice). Over a 40-bar
    piece the shipped 0.65 puts that at b26, so a block spanning b2-33 must exchange every 2 bars
    up to there and every 1 after -- and exactly one such change of period.

    Falsifiable three ways: a block that never escalates gives one period, a block that escalates
    per-block rather than per-piece puts the change somewhere else, and a period that keeps halving
    gives more than two."""
    r = load_recipes()
    specs = realise_device(recipe=r.device("D.trade"), start_bar=2, bars=32, key="C",
                           cell=_cell(), progression=_progression(32), total_bars=_TOTAL)
    # The SOPRANO turn is the exchange period (the bass turn is its asymmetric `_bass_led_bars`,
    # a fixed 1 here, section 5.17); the escalation HALVES the soprano turn 2 -> 1 at the press.
    soprano = [(s.start_bar, s.bars) for s in specs if s.lead_role == "soprano"]
    assert all(n == 2 for b, n in soprano if b < 26), f"before the press the soprano turn is 2: {soprano}"
    assert all(n == 1 for b, n in soprano if b > 26), f"after the press the soprano turn is 1: {soprano}"
    sop_bars = [n for _b, n in soprano]
    changes = sum(1 for a, b in zip(sop_bars, sop_bars[1:]) if a != b)
    assert changes == 1, f"the soprano period must change exactly once, got {changes}: {soprano}"
    roles = [s.lead_role for s in specs]
    assert all(a != b for a, b in zip(roles, roles[1:])), (
        f"the carrier must still alternate across the escalation, got {roles}")


def check_a_device_with_no_escalation_keeps_one_period():
    """The rejecting side: `swap_halves_at` absent leaves the period fixed for the whole block, so
    a slice that has not opted in composes exactly as before. Falsifiable: an escalation hardcoded
    into `_trade_specs` rather than read from the recipe would split this block too."""
    from dataclasses import replace
    r = load_recipes()
    flat = replace(r.device("D.trade"), swap_halves_at=None)
    specs = realise_device(recipe=flat, start_bar=2, bars=32, key="C",
                           cell=_cell(), progression=_progression(32), total_bars=_TOTAL)
    # No escalation: the period is fixed for the whole block -- a soprano turn of the nominal 2, a
    # bass turn of its asymmetric 1 (section 5.17), and never any other value.
    assert {s.bars for s in specs if s.lead_role == "soprano"} == {2}, (
        f"with no escalation every soprano turn is the nominal 2, got {[s.bars for s in specs]}")
    assert {s.bars for s in specs if s.lead_role == "bass"} == {1}, (
        f"the bass turn is a fixed asymmetric 1, got {[s.bars for s in specs]}")
