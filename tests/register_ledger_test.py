"""The SeamLedger and its validator (register_authority_specs.md S4.5). SeamRow invariants, the
body-scoped order-row policy (distinct bodies get none), and one E007 reject per checked class:
reach, compass, order (crossing), clearance, apex_supremacy, re-entry-after-tacet.
"""
from fractions import Fraction

import pytest

from common.domain import Scoring
from common.domain_instrument import Instrument
from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand, RegisterEvent,
                                    RegisterFrame, RegisterScript)
from common.domain_register_ledger import SeamRow
from common.testing.dto_builders import a_scoring
from planner.plan_invariants_register import validate_register_plan
from planner.register_ledger_build import build_seam_ledger

_BL = Fraction(1, 2)
_M4 = {"continuation": 13, "entry": 24, "sequence_walk": 10, "exchange": 13, "gather": 14}


def _w(target, lo=None, hi=None):
    return BarWindow(target=target, lo=lo if lo is not None else target - 5,
                     hi=hi if hi is not None else target + 5)


def _script(bars: dict, events=()):
    return RegisterScript(bars={v: tuple(w) for v, w in bars.items()}, events=events)


def _frame(shape="mid_crest", apex=90):
    voices = (0, 1)
    return RegisterFrame(home={v: HomeBand(70.0 if v == 0 else 54.0, 3) for v in voices},
                         shape={v: shape for v in voices}, opening={v: 0 for v in voices},
                         apex=ApexSpan(1, 40, {v: apex for v in voices}),
                         gather=GatherSpec(3, {v: 60 for v in voices}), home_shift=None)


def _singleton_frame(apex_lo=2, apex_hi=2, apex=80):
    voices = (0, 1)
    return RegisterFrame(home={v: HomeBand(70.0 if v == 0 else 54.0, 3) for v in voices},
                         shape={v: "late_singleton" for v in voices}, opening={v: 0 for v in voices},
                         apex=ApexSpan(apex_lo, apex_hi, {v: apex for v in voices}),
                         gather=GatherSpec(3, {v: 60 for v in voices}), home_shift=None)


def _validate(script, frame, scoring, ledger):
    return validate_register_plan(ledger=ledger, script=script, frame=frame, scoring=scoring,
                                  bar_length=_BL, report_only=True)


# ---- SeamRow invariants -----------------------------------------------------

def check_pair_row_binds_a_pair_not_a_voice() -> None:
    with pytest.raises(AssertionError, match="binds a pair"):
        SeamRow(kind="order", boundary=Fraction(0), seam_type="continuation", voice=0,
                pair=None, proof="geometry", exit_mode="hull", bound=0)


def check_reach_row_binds_a_voice_not_a_pair() -> None:
    with pytest.raises(AssertionError, match="binds one voice"):
        SeamRow(kind="reach", boundary=Fraction(0), seam_type="continuation", voice=None,
                pair=(0, 1), proof="geometry", exit_mode="hull", bound=13)


# ---- order-row policy -------------------------------------------------------

def check_shared_body_pair_gets_an_order_row() -> None:
    script = _script({0: [_w(72), _w(72)], 1: [_w(52), _w(52)]})
    ledger = build_seam_ledger(script=script, events=(), frame=_frame(), scoring=a_scoring(),
                               m4_bounds=_M4, bar_length=_BL)
    assert any(r.kind == "order" for r in ledger)


def check_distinct_body_pair_gets_no_order_row() -> None:
    consort = Scoring(assignments={0: _inst("violin", 55, 91), 1: _inst("cello", 36, 76)},
                      preferences={0: "high", 1: "low"})
    script = _script({0: [_w(72), _w(72)], 1: [_w(52), _w(52)]})
    ledger = build_seam_ledger(script=script, events=(), frame=_frame(), scoring=consort,
                               m4_bounds=_M4, bar_length=_BL)
    assert not any(r.kind == "order" for r in ledger)


# ---- validator E007 rejects -------------------------------------------------

def check_reach_violation_is_reported() -> None:
    script = _script({0: [_w(60), _w(90)], 1: [_w(52), _w(52)]})   # 30 st > continuation 13
    ledger = build_seam_ledger(script=script, events=(), frame=_frame(), scoring=a_scoring(),
                               m4_bounds=_M4, bar_length=_BL)
    assert any("reach" in v for v in _validate(script, _frame(), a_scoring(), ledger))


def check_compass_violation_is_reported() -> None:
    script = _script({0: [_w(88, hi=200)], 1: [_w(52)]})           # hi 200 over the compass
    assert any("compass" in v for v in _validate(script, _frame(), a_scoring(), ()))


def check_crossing_is_reported() -> None:
    script = _script({0: [_w(40)], 1: [_w(60)]})                   # upper below lower
    ledger = build_seam_ledger(script=script, events=(), frame=_frame(), scoring=a_scoring(),
                               m4_bounds=_M4, bar_length=_BL)
    assert any("order" in v and "crossing" in v for v in _validate(script, _frame(), a_scoring(), ledger))


def check_clearance_violation_is_reported() -> None:
    script = _script({0: [_w(58)], 1: [_w(54)]})                   # 4 st < FIGURATION_SUPPORT_CLEARANCE
    ledger = build_seam_ledger(script=script, events=(), frame=_frame(), scoring=a_scoring(),
                               m4_bounds=_M4, bar_length=_BL)
    assert any("clearance" in v for v in _validate(script, _frame(), a_scoring(), ledger))


def check_apex_supremacy_is_reported() -> None:
    script = _script({0: [_w(72, hi=88)], 1: [_w(52)]})            # hi 88 > apex 80, corridor
    assert any("apex_supremacy" in v
               for v in _validate(script, _frame(shape="early_corridor", apex=80), a_scoring(), ()))


def check_late_singleton_above_apex_inside_range_is_exempt() -> None:
    """A late_singleton's cushioned window MAY exceed the apex INSIDE the apex-bar range
    (S4.5 apex_supremacy carve-out): no fault there. Exercises the `singleton` True branch the
    early_corridor fixture never reaches."""
    frame = _singleton_frame(apex_lo=2, apex_hi=2, apex=80)
    script = _script({0: [_w(72), _w(72, hi=88)], 1: [_w(52), _w(52)]})   # bar 2 hi 88 > apex 80, in range
    assert not any("apex_supremacy" in v for v in _validate(script, frame, a_scoring(), ()))


def check_late_singleton_above_apex_outside_range_is_reported() -> None:
    """OUTSIDE the apex-bar range the carve-out lapses: a late_singleton over the apex still
    reports apex_supremacy (S4.5)."""
    frame = _singleton_frame(apex_lo=2, apex_hi=2, apex=80)
    script = _script({0: [_w(72, hi=88), _w(72)], 1: [_w(52), _w(52)]})   # bar 1 hi 88 > apex 80, out of range
    assert any("apex_supremacy" in v for v in _validate(script, frame, a_scoring(), ()))


def check_reentry_after_tacet_is_reported() -> None:
    script = _script({0: [_w(60), None, _w(60)], 1: [_w(52), _w(52), _w(52)]}, events=())
    assert any("reentry" in v for v in _validate(script, _frame(), a_scoring(), ()))


def _inst(name, low, high):
    return Instrument(name=name, sounding_low=low, sounding_high=high, written_low=low,
                      written_high=high, transposition=0, monophonic=True, body=name)
