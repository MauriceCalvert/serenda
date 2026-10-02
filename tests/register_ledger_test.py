"""The SeamLedger and its validator (register_authority_specs.md S4.5). SeamRow invariants, the
order-row policy (the rows come from the formation's ORDER pairs, `Formation.order_pairs()`: adjacent parts of a
body's declared order, so a distinct-body pair gets none, and a scoring with no formation is refused;
nvoice_parts.md S5.1-S5.2, S10.6 item 58), the pair rows per (pair, bar, window) with
their class and bound (prelude_voices.md S1.0 C13), and one E007 reject per checked class: reach,
compass, order (crossing), clearance, apex_supremacy, re-entry-after-tacet. The principal_runner rows (S1.3 B1b):
one per spun chord window the walk is scripted in, anchored at the runner's planned root, judged at every window,
refused malformed (no runner or anchor, a runner outside the pair, an anchor on another class), oriented by the
texture's stamped side (`SpanTexture.runner_above`) and kept for a pair of every class until K7's geometry gates a
distinct one (S10.6 item 52).
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import Scoring
from common.domain_instrument import Instrument
from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand,
                                    RegisterFrame, RegisterScript)
from common.domain import FigurationSpec, GestureCell, HarmonicGrid
from common.domain_register_ledger import PAIR_CLASS_LINE_LINE, PAIR_CLASS_PRINCIPAL_RUNNER, SeamRow
from common.formation_load import load_formation
from common.testing.dto_builders import a_figuration_spec, a_scoring, a_slot, a_textured, a_variant, a_per_voice_reach
from common.testing.scoring_builders import a_keyboard_scoring
from planner.plan_invariants_register import validate_register_plan
from planner.register_ledger_build import build_seam_ledger
from tests.runner_door_fixture import with_runner_door

_BL = Fraction(1, 2)
_M4 = {"continuation": 13, "entry": 24, "sequence_walk": 10, "exchange": 13, "gather": 14}
# The two-part keyboard as production scores it (formation keyboard_2: one body, order [upper, lower]; RH 53-89,
# LH 29-65): its one order pair is (0, 1).
_KEYBOARD: Scoring = a_keyboard_scoring()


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
    ({"runner": 0}, "names its runner"),
    ({"anchor": 60}, "names its runner"),
    ({"pair_class": PAIR_CLASS_PRINCIPAL_RUNNER}, "names its runner"),
    ({"pair_class": PAIR_CLASS_PRINCIPAL_RUNNER, "runner": 0}, "names its runner"),
    ({"pair_class": PAIR_CLASS_PRINCIPAL_RUNNER, "runner": 2, "anchor": 60}, "names its runner"),
], ids=["unknown class", "no class", "no bar", "bar 0", "negative window", "retired clearance kind",
        "line_line with a runner", "line_line with an anchor", "principal_runner bare", "principal_runner unanchored",
        "runner outside the pair"])
def check_a_malformed_pair_row_is_refused(changes: dict, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        _pair_row(**changes)


@pytest.mark.parametrize("stray", [{"bar": 2}, {"pair_class": PAIR_CLASS_LINE_LINE}, {"window": 1}, {"runner": 0},
                                   {"anchor": 60}], ids=["bar", "class", "window", "runner", "anchor"])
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
    ledger = build_seam_ledger(figurations=[], grid=None, script=script, events=(), frame=_frame(), scoring=_KEYBOARD, m4_bounds=a_per_voice_reach(_M4),
                               bar_length=_BL)
    rows = [r for r in ledger if r.kind == "order"]
    assert [(r.pair, r.bar, r.window) for r in rows] == [((0, 1), 1, 0), ((0, 1), 3, 0), ((0, 1), 3, 1)]
    assert {(r.pair_class, r.bound) for r in rows} == {(PAIR_CLASS_LINE_LINE, 8)}
    assert [r.boundary for r in rows] == [Fraction(0), 2 * _BL, 2 * _BL]


@pytest.mark.parametrize("gap, reported", [(7, True), (8, False)])
def check_the_line_line_bound_is_the_minor_sixth(gap: int, reported: bool) -> None:
    script = _script({0: [_w(52 + gap)], 1: [_w(52)]})
    ledger = build_seam_ledger(figurations=[], grid=None, script=script, events=(), frame=_frame(), scoring=_KEYBOARD, m4_bounds=a_per_voice_reach(_M4),
                               bar_length=_BL)
    found = [v for v in _validate(script, _frame(), _KEYBOARD, ledger) if v.startswith("clearance")]
    assert found == ([f"clearance v0/1 bar 1: {gap} < 8"] if reported else [])


def check_crossing_and_clearance_stay_distinct() -> None:
    """A crossing bar reports the crossing ALONE (never a clearance too); a close bar reports the clearance."""
    script = _script({0: [_w(40), _w(56)], 1: [_w(60), _w(52)]})
    ledger = build_seam_ledger(figurations=[], grid=None, script=script, events=(), frame=_frame(), scoring=_KEYBOARD, m4_bounds=a_per_voice_reach(_M4),
                               bar_length=_BL)
    assert [v for v in _validate(script, _frame(), _KEYBOARD, ledger) if v.startswith(("order", "clearance"))] == [
        "order v0/1 bar 1: 40 < 60 (crossing)", "clearance v0/1 bar 2: 4 < 8"]


def check_the_validator_reads_the_rows_bound_and_the_first_window_only() -> None:
    """The bound is the ROW's (a bound-0 row judges the same bar clean); a violating later window is not judged
    at S1.0."""
    script = RegisterScript(bars={0: (_w(58),), 1: (_w(54),)}, events=(),
                            later={(0, 1, 1): _w(40), (1, 1, 1): _w(60)})
    ledger = build_seam_ledger(figurations=[], grid=None, script=script, events=(), frame=_frame(), scoring=_KEYBOARD, m4_bounds=a_per_voice_reach(_M4),
                               bar_length=_BL)
    assert [v for v in _validate(script, _frame(), _KEYBOARD, ledger) if v.startswith(("order", "clearance"))] == [
        "clearance v0/1 bar 1: 4 < 8"], "w=1 crosses and is not judged"
    loose = tuple(_pair_row(bound=0) if r.kind == "order" and r.window == 0 else r for r in ledger)
    assert not [v for v in _validate(script, _frame(), _KEYBOARD, loose) if v.startswith(("order", "clearance"))]


@pytest.mark.parametrize("other", [{0: [_w(72), _w(72)], 1: [_w(52), None]}, {0: [_w(72), _w(72)]},
                                   {0: [_w(72)], 1: [_w(52)]}], ids=["tacet window", "missing voice", "fewer bars"])
def check_a_ledger_from_another_script_is_refused(other: dict) -> None:
    """A pair row the script it is judged against does not seat -- a TACET window, or a voice the script lacks:
    the ledger proves another script, and says so rather than raising a bare lookup error."""
    built = _script({0: [_w(72), _w(72)], 1: [_w(52), _w(52)]})
    ledger = build_seam_ledger(figurations=[], grid=None, script=built, events=(), frame=_frame(), scoring=_KEYBOARD, m4_bounds=a_per_voice_reach(_M4),
                               bar_length=_BL)
    with pytest.raises(AssertionError, match="was not built from this script"):
        _validate(_script(other), _frame(), _KEYBOARD, ledger)


# ---- order-row policy -------------------------------------------------------

def check_shared_body_pair_gets_an_order_row() -> None:
    """keyboard_2's one order pair, (0, 1) upper first, gets a line_line row per scripted bar."""
    script = _script({0: [_w(72), _w(72)], 1: [_w(52), _w(52)]})
    ledger = build_seam_ledger(figurations=[], grid=None, script=script, events=(), frame=_frame(), scoring=_KEYBOARD,
                               m4_bounds=a_per_voice_reach(_M4), bar_length=_BL)
    assert [(r.pair, r.bar, r.pair_class) for r in ledger if r.kind == "order"] == [
        ((0, 1), 1, PAIR_CLASS_LINE_LINE), ((0, 1), 2, PAIR_CLASS_LINE_LINE)]


def _duo() -> Scoring:
    """Two players (formation duo_2: a body each, so no order pair), each on its own instrument."""
    return Scoring(assignments={0: _inst("violin", 55, 91), 1: _inst("cello", 36, 76)},
                   formation=load_formation("duo_2"))


def check_distinct_body_pair_gets_no_order_row() -> None:
    script = _script({0: [_w(72), _w(72)], 1: [_w(52), _w(52)]})
    ledger = build_seam_ledger(figurations=[], grid=None, script=script, events=(), frame=_frame(), scoring=_duo(),
                               m4_bounds=a_per_voice_reach(_M4), bar_length=_BL)
    assert not any(r.kind == "order" for r in ledger)


def check_the_order_rows_follow_the_formations_body_order_not_the_part_index() -> None:
    """The row's upper part is the one the BODY's declared order puts first (`order_pairs()`), never the lower index:
    keyboard_2 with its body order reversed ([lower, upper]) orders the pair (1, 0)."""
    formation = load_formation("keyboard_2")
    (body,) = formation.bodies
    reversed_order = replace(formation, bodies=(replace(body, order=tuple(reversed(body.order))),))
    script = _script({0: [_w(52)], 1: [_w(72)]})
    ledger = build_seam_ledger(figurations=[], grid=None, script=script, events=(), frame=_frame(),
                               scoring=replace(_KEYBOARD, formation=reversed_order), m4_bounds=a_per_voice_reach(_M4), bar_length=_BL)
    assert [r.pair for r in ledger if r.kind == "order"] == [(1, 0)]


def check_only_adjacent_parts_of_a_body_are_an_order_pair() -> None:
    """keyboard_3_rh's body order [upper, middle, lower] orders (0, 1) and (1, 2) -- the outer pair (0, 2), in one
    body but not adjacent, gets no row (S10.6 item 58)."""
    scoring = a_keyboard_scoring(voice_count=3)
    script = _script({0: [_w(76)], 1: [_w(64)], 2: [_w(48)]})
    ledger = build_seam_ledger(figurations=[], grid=None, script=script, events=(), frame=_frame(), scoring=scoring,
                               m4_bounds=a_per_voice_reach(_M4), bar_length=_BL)
    assert [r.pair for r in ledger if r.kind == "order"] == [(0, 1), (1, 2)]


def check_a_scoring_with_no_formation_is_refused() -> None:
    """Must-reject (S36): no formation states no pair's order, so the ledger refuses rather than reading one."""
    script = _script({0: [_w(72)], 1: [_w(52)]})
    with pytest.raises(AssertionError, match="the scoring carries no formation, so no pair's order is stated"):
        build_seam_ledger(figurations=[], grid=None, script=script, events=(), frame=_frame(), scoring=a_scoring(),
                          m4_bounds=a_per_voice_reach(_M4), bar_length=_BL)


# ---- validator E007 rejects -------------------------------------------------

def check_reach_violation_is_reported() -> None:
    script = _script({0: [_w(60), _w(90)], 1: [_w(52), _w(52)]})   # 30 st > continuation 13
    ledger = build_seam_ledger(figurations=[], grid=None, script=script, events=(), frame=_frame(), scoring=_KEYBOARD,
                               m4_bounds=a_per_voice_reach(_M4), bar_length=_BL)
    assert any("reach" in v for v in _validate(script, _frame(), _KEYBOARD, ledger))


def check_compass_violation_is_reported() -> None:
    script = _script({0: [_w(88, hi=200)], 1: [_w(52)]})           # hi 200 over the compass
    assert any("compass" in v for v in _validate(script, _frame(), _KEYBOARD, ()))


def check_crossing_is_reported() -> None:
    script = _script({0: [_w(40)], 1: [_w(60)]})                   # upper below lower
    ledger = build_seam_ledger(figurations=[], grid=None, script=script, events=(), frame=_frame(), scoring=_KEYBOARD,
                               m4_bounds=a_per_voice_reach(_M4), bar_length=_BL)
    assert any("order" in v and "crossing" in v for v in _validate(script, _frame(), _KEYBOARD, ledger))


def check_clearance_violation_is_reported() -> None:
    script = _script({0: [_w(58)], 1: [_w(54)]})                   # 4 st < FIGURATION_SUPPORT_CLEARANCE
    ledger = build_seam_ledger(figurations=[], grid=None, script=script, events=(), frame=_frame(), scoring=_KEYBOARD,
                               m4_bounds=a_per_voice_reach(_M4), bar_length=_BL)
    assert any("clearance" in v for v in _validate(script, _frame(), _KEYBOARD, ledger))


def check_apex_supremacy_is_reported() -> None:
    script = _script({0: [_w(72, hi=88)], 1: [_w(52)]})            # hi 88 > apex 80, corridor
    assert any("apex_supremacy" in v
               for v in _validate(script, _frame(shape="early_corridor", apex=80), _KEYBOARD, ()))


def check_late_singleton_above_apex_inside_range_is_exempt() -> None:
    """A late_singleton's cushioned window MAY exceed the apex INSIDE the apex-bar range
    (S4.5 apex_supremacy carve-out): no fault there. Exercises the `singleton` True branch the
    early_corridor fixture never reaches."""
    frame = _singleton_frame(apex_lo=2, apex_hi=2, apex=80)
    script = _script({0: [_w(72), _w(72, hi=88)], 1: [_w(52), _w(52)]})   # bar 2 hi 88 > apex 80, in range
    assert not any("apex_supremacy" in v for v in _validate(script, frame, _KEYBOARD, ()))


def check_late_singleton_above_apex_outside_range_is_reported() -> None:
    """OUTSIDE the apex-bar range the carve-out lapses: a late_singleton over the apex still
    reports apex_supremacy (S4.5)."""
    frame = _singleton_frame(apex_lo=2, apex_hi=2, apex=80)
    script = _script({0: [_w(72, hi=88), _w(72)], 1: [_w(52), _w(52)]})   # bar 1 hi 88 > apex 80, out of range
    assert any("apex_supremacy" in v for v in _validate(script, frame, _KEYBOARD, ()))


def check_reentry_after_tacet_is_reported() -> None:
    script = _script({0: [_w(60), None, _w(60)], 1: [_w(52), _w(52), _w(52)]}, events=())
    assert any("reentry" in v for v in _validate(script, _frame(), _KEYBOARD, ()))


def _inst(name, low, high):
    return Instrument(name=name, sounding_low=low, sounding_high=high, written_low=low,
                      written_high=high, transposition=0, monophonic=True, body=name, stem=name, gm_program=6)


# ---- principal_runner rows (S1.3 B1b) ----------------------------------------

_CELL = GestureCell(intervals=(1, 1), durations=(Fraction(1, 4),) * 3)
_TONIC = a_slot()
_WHOLE = HarmonicGrid(slots=(_TONIC,))                                                   # C throughout
_SPLIT = HarmonicGrid(slots=(replace(_TONIC, end=Fraction(1, 2)), a_slot(
    start=Fraction(1, 2), function="D", numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2}))))   # C | G


def _spun(fig_target: int, scoring: Scoring = _KEYBOARD, grid: HarmonicGrid = _WHOLE) -> FigurationSpec:
    """One soprano-led spun bar (the figure on v0, the walk on v1), the figure planned at *fig_target*, seated as the
    texture planner stamps it: the ledger reads the runner, the walk and their side off the planned texture
    (`span_frame.texture_of`), and each window's runner root off fill 1's door, planned here at the trajectory seat
    over *grid*'s windows (`tests.runner_door_fixture`; figure_memory.md S3.4)."""
    spec = a_textured(spec=replace(
        a_figuration_spec(start_bar=1, bars=1, gait_variant=a_variant(register_targets=(fig_target,))),
        spun_cell=_CELL, figure_family="spun_gesture"), scoring=scoring)
    (doored,) = with_runner_door(figurations=[spec], grid=grid, bar_length=Fraction(1), scoring=scoring)
    return doored


def _runner_ledger(script: RegisterScript, grid: HarmonicGrid, fig_target: int,
                   scoring: Scoring = _KEYBOARD) -> tuple[SeamRow, ...]:
    return build_seam_ledger(figurations=[_spun(fig_target, scoring, grid)], grid=grid, script=script, events=(),
                             frame=_frame(), scoring=scoring, m4_bounds=a_per_voice_reach(_M4), bar_length=Fraction(1))


def _runner_faults(script: RegisterScript, grid: HarmonicGrid, fig_target: int) -> list[str]:
    ledger = _runner_ledger(script, grid, fig_target)
    return [v for v in validate_register_plan(ledger=ledger, script=script, frame=_frame(), scoring=_KEYBOARD,
                                              bar_length=Fraction(1), report_only=True) if "principal_runner" in v]


def check_a_principal_runner_row_per_window_the_walk_holds() -> None:
    """A split bar under a figure planned at 72: one row per window, the runner's root carried (72 on C, 67 on G),
    the runner the pair's upper voice under a soprano-led figure."""
    script = RegisterScript(bars={1: (_w(60),)}, events=(), later={(1, 1, 1): _w(55)})
    rows = [r for r in _runner_ledger(script, _SPLIT, 72) if r.pair_class == PAIR_CLASS_PRINCIPAL_RUNNER]
    assert [(r.pair, r.runner, r.bar, r.window, r.anchor, r.bound) for r in rows] == [
        ((0, 1), 0, 1, 0, 72, 8), ((0, 1), 0, 1, 1, 67, 8)]


def check_a_principal_runner_row_is_oriented_by_the_stamped_side_not_the_part_index() -> None:
    """The pair is (upper, lower) by the texture's STAMPED side (`SpanTexture.runner_above`, S4.5): the same runner v0
    stamped BELOW its principal orders the row (1, 0) -- the side K7's geometry may give a distinct pair -- where the
    part order alone would order it (0, 1)."""
    script = RegisterScript(bars={1: (_w(60),)}, events=())
    spec = _spun(72)
    below = replace(spec, texture=replace(spec.texture, runner_above=False))
    rows = [r for r in build_seam_ledger(figurations=[below], grid=_WHOLE, script=script, events=(), frame=_frame(),
                                         scoring=_KEYBOARD, m4_bounds=a_per_voice_reach(_M4), bar_length=Fraction(1))
            if r.pair_class == PAIR_CLASS_PRINCIPAL_RUNNER]
    assert [(r.pair, r.runner) for r in rows] == [((1, 0), 0)]


def check_a_distinct_body_principal_keeps_its_principal_runner_rows() -> None:
    """S10.6 item 52: the shared-body gate on the principal_runner rows is DEFERRED to K7 -- on duo_2 (two bodies, no
    order pair, so no line_line row) the runner/principal pair still gets its row per window the walk holds, oriented
    by the side the formation gives (part order across bodies: the runner v0 above)."""
    script = RegisterScript(bars={1: (_w(60),)}, events=(), later={(1, 1, 1): _w(55)})
    ledger = _runner_ledger(script, _SPLIT, 72, scoring=_duo())
    assert not [r for r in ledger if r.pair_class == PAIR_CLASS_LINE_LINE]
    assert [(r.pair, r.runner, r.bar, r.window, r.bound) for r in ledger
            if r.pair_class == PAIR_CLASS_PRINCIPAL_RUNNER] == [((0, 1), 0, 1, 0, 8), ((0, 1), 0, 1, 1, 8)]


def check_a_tacet_walk_binds_no_principal_runner_row() -> None:
    script = RegisterScript(bars={1: (None,)}, events=())
    assert not [r for r in _runner_ledger(script, _WHOLE, 72) if r.pair_class == PAIR_CLASS_PRINCIPAL_RUNNER]


def check_a_walk_clear_of_its_runner_on_every_window_is_clean() -> None:
    script = RegisterScript(bars={1: (_w(60),)}, events=(), later={(1, 1, 1): _w(55)})
    assert _runner_faults(script, _SPLIT, 72) == []


@pytest.mark.parametrize("w0, w1, faults", [
    (60, 62, ["clearance principal_runner v0/1 bar 1 w1: 5 < 8"]),
    (72, 55, ["clearance principal_runner v0/1 bar 1 w0: 0 < 8"]),
    (74, 55, ["order principal_runner v0/1 bar 1 w0: 72 < 74 (crossing)"]),
], ids=["short at the later window", "the runner's own octave", "a crossing"])
def check_a_walk_short_of_its_runner_is_reported_at_its_window(w0: int, w1: int, faults: list[str]) -> None:
    """Must-reject: the walk's seat judged against the runner root the row carries, at w0 and at w1 alike."""
    script = RegisterScript(bars={1: (_w(w0),)}, events=(), later={(1, 1, 1): _w(w1)})
    assert _runner_faults(script, _SPLIT, 72) == faults


def check_a_principal_runner_ledger_from_another_script_is_refused() -> None:
    """Must-reject: a row naming a later window the judged script does not seat."""
    built = RegisterScript(bars={1: (_w(60),)}, events=(), later={(1, 1, 1): _w(55)})
    ledger = _runner_ledger(built, _SPLIT, 72)
    with pytest.raises(AssertionError, match="was not built from this script"):
        validate_register_plan(ledger=ledger, script=RegisterScript(bars={1: (_w(60),)}, events=()), frame=_frame(),
                               scoring=_KEYBOARD, bar_length=Fraction(1), report_only=True)


def check_spun_spans_without_a_grid_are_refused() -> None:
    with pytest.raises(AssertionError, match="no harmonic grid"):
        build_seam_ledger(figurations=[_spun(72)], grid=None, script=RegisterScript(bars={1: (_w(60),)}, events=()),
                          events=(), frame=_frame(), scoring=_KEYBOARD, m4_bounds=a_per_voice_reach(_M4), bar_length=Fraction(1))
