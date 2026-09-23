"""The SeamLedger and its validator (register_authority_specs.md S4.5). SeamRow invariants, the
body-scoped order-row policy (distinct bodies get none), the pair rows per (pair, bar, window) with
their class and bound (prelude_voices.md S1.0 C13), and one E007 reject per checked class: reach,
compass, order (crossing), clearance, apex_supremacy, re-entry-after-tacet.
"""
from fractions import Fraction

import pytest

from common.domain import Scoring
from common.domain_instrument import Instrument
from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand,
                                    RegisterFrame, RegisterScript)
from common.domain_register_ledger import PAIR_CLASS_LINE_LINE, SeamRow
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


def _pair_row(**changes: object) -> SeamRow:
    fields = dict(kind="order", boundary=Fraction(0), seam_type="continuation", voice=None, pair=(0, 1),
                  proof="geometry", exit_mode="hull", bound=8, pair_class=PAIR_CLASS_LINE_LINE, bar=1, window=0)
    return SeamRow(**{**fields, **changes})


@pytest.mark.parametrize("changes, match", [
    ({"pair_class": "tenor_bass"}, "is not one of"),
    ({"pair_class": None}, "is not one of"),
    ({"bar": None}, "names no bar"),
    ({"bar": 0}, "names no bar"),
    ({"window": -1}, "names no bar"),
    ({"kind": "clearance"}, "not in"),
], ids=["unknown class", "no class", "no bar", "bar 0", "negative window", "retired clearance kind"])
def check_a_malformed_pair_row_is_refused(changes: dict, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        _pair_row(**changes)


@pytest.mark.parametrize("stray", [{"bar": 2}, {"pair_class": PAIR_CLASS_LINE_LINE}, {"window": 1}],
                         ids=["bar", "class", "window"])
def check_a_voice_row_carries_no_pair_fields(stray: dict) -> None:
    with pytest.raises(AssertionError, match="binds one voice"):
        SeamRow(kind="reach", boundary=Fraction(0), seam_type="continuation", voice=0, pair=None,
                proof="geometry", exit_mode="hull", bound=13, **stray)


# ---- pair rows (S1.0 C13) ---------------------------------------------------

def check_a_pair_row_per_bar_and_window_where_both_voices_sound() -> None:
    """Pair, then bar, then window: bar 2 is TACET in the lower voice and binds nothing; bar 3 is split and
    both voices hold its later window, so it has a w=1 row too."""
    script = RegisterScript(bars={0: (_w(72), _w(72), _w(72)), 1: (_w(52), None, _w(52))}, events=(),
                            later={(0, 3, 1): _w(74), (1, 3, 1): _w(50)})
    ledger = build_seam_ledger(script=script, events=(), frame=_frame(), scoring=a_scoring(), m4_bounds=_M4,
                               bar_length=_BL)
    rows = [r for r in ledger if r.kind == "order"]
    assert [(r.pair, r.bar, r.window) for r in rows] == [((0, 1), 1, 0), ((0, 1), 3, 0), ((0, 1), 3, 1)]
    assert {(r.pair_class, r.bound) for r in rows} == {(PAIR_CLASS_LINE_LINE, 8)}
    assert [r.boundary for r in rows] == [Fraction(0), 2 * _BL, 2 * _BL]


@pytest.mark.parametrize("gap, reported", [(7, True), (8, False)])
def check_the_line_line_bound_is_the_minor_sixth(gap: int, reported: bool) -> None:
    script = _script({0: [_w(52 + gap)], 1: [_w(52)]})
    ledger = build_seam_ledger(script=script, events=(), frame=_frame(), scoring=a_scoring(), m4_bounds=_M4,
                               bar_length=_BL)
    found = [v for v in _validate(script, _frame(), a_scoring(), ledger) if v.startswith("clearance")]
    assert found == ([f"clearance v0/1 bar 1: {gap} < 8"] if reported else [])


def check_crossing_and_clearance_stay_distinct() -> None:
    """A crossing bar reports the crossing ALONE (never a clearance too); a close bar reports the clearance."""
    script = _script({0: [_w(40), _w(56)], 1: [_w(60), _w(52)]})
    ledger = build_seam_ledger(script=script, events=(), frame=_frame(), scoring=a_scoring(), m4_bounds=_M4,
                               bar_length=_BL)
    assert [v for v in _validate(script, _frame(), a_scoring(), ledger) if v.startswith(("order", "clearance"))] == [
        "order v0/1 bar 1: 40 < 60 (crossing)", "clearance v0/1 bar 2: 4 < 8"]


def check_the_validator_reads_the_rows_bound_and_the_first_window_only() -> None:
    """The bound is the ROW's (a bound-0 row judges the same bar clean); a violating later window is not judged
    at S1.0."""
    script = RegisterScript(bars={0: (_w(58),), 1: (_w(54),)}, events=(),
                            later={(0, 1, 1): _w(40), (1, 1, 1): _w(60)})
    ledger = build_seam_ledger(script=script, events=(), frame=_frame(), scoring=a_scoring(), m4_bounds=_M4,
                               bar_length=_BL)
    assert [v for v in _validate(script, _frame(), a_scoring(), ledger) if v.startswith(("order", "clearance"))] == [
        "clearance v0/1 bar 1: 4 < 8"], "w=1 crosses and is not judged"
    loose = tuple(_pair_row(bound=0) if r.kind == "order" and r.window == 0 else r for r in ledger)
    assert not [v for v in _validate(script, _frame(), a_scoring(), loose) if v.startswith(("order", "clearance"))]


@pytest.mark.parametrize("other", [{0: [_w(72), _w(72)], 1: [_w(52), None]}, {0: [_w(72), _w(72)]},
                                   {0: [_w(72)], 1: [_w(52)]}], ids=["tacet window", "missing voice", "fewer bars"])
def check_a_ledger_from_another_script_is_refused(other: dict) -> None:
    """A pair row the script it is judged against does not seat -- a TACET window, or a voice the script lacks:
    the ledger proves another script, and says so rather than raising a bare lookup error."""
    built = _script({0: [_w(72), _w(72)], 1: [_w(52), _w(52)]})
    ledger = build_seam_ledger(script=built, events=(), frame=_frame(), scoring=a_scoring(), m4_bounds=_M4,
                               bar_length=_BL)
    with pytest.raises(AssertionError, match="was not built from this script"):
        _validate(_script(other), _frame(), a_scoring(), ledger)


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
