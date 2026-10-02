"""KB3.8b: the register ledger at three rows (`planner.register_rank_bounds`, `planner.register_companion_ledger`,
the validator's anchored and later-window pair reads; `prelude_voices_s2_plan.md` S2.13, re-keyed by row).

Per-row reach bounds (each voice reads its part's row; an unmeasured or untrusted kind falls to the row's
continuation), the companion rows of a joint secondary script (companion_runner anchored at the runner's lane
extreme, companion_companion at A2, each bound the floor's ceiling), no line_line row in a bar that seats a secondary,
and the validator judging the rows on the windows they name. Must-rejects (E007): an untrusted continuation, a
3-row read with no formation, a secondary moved under its floor (the validator names the row), a companion row
naming no runner.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain_register import BarWindow
from common.domain_register_ledger import PAIR_CLASS_COMPANION_COMPANION, PAIR_CLASS_COMPANION_RUNNER, \
    PAIR_CLASS_LINE_LINE, SeamRow
from common.testing.dto_builders import a_scoring
from planner.plan_invariants_register import validate_register_plan
from planner.register_frame_load import SeamBound, load_register_frame
from planner.register_ledger_build import build_seam_ledger
from planner.register_rank_bounds import reach_bounds, reach_bounds_by_voice
from planner.register_script_costs_spans import build_dp_spans
from planner.register_script_solve import solve_register_script
from register.support_seat import planned_runner_lane
from tests.register_secondary_nodes_test import BL, PRINCIPAL, RUNNER, SECONDARY, SPLIT, _frame, _span, _trio

_TRUSTED = SeamBound(p50=2.0, p95=7.0, p99=9.6, n=300, trusted=True)


def check_two_row_bounds_are_one_table_for_every_voice() -> None:
    scoring = a_scoring()
    bounds = reach_bounds_by_voice(artefact=load_register_frame(slice_name="preludes"), scoring=scoring)
    assert set(bounds) == set(scoring.assignments) and bounds[0] == bounds[1]


def check_three_row_bounds_are_each_parts_row_with_the_continuation_fallback() -> None:
    """The middle reads the middle row: its continuation p99, `entry` the continuation, an untrusted or unmeasured
    kind the continuation too."""
    artefact = load_register_frame(slice_name="preludes_3v")
    bounds = reach_bounds_by_voice(artefact=artefact, scoring=_trio())
    for voice, row in enumerate(("upper", "middle", "lower")):
        table = artefact.row_seam_bounds[row]
        cont = round(table["continuation"].p99)
        assert bounds[voice]["continuation"] == cont == bounds[voice]["entry"]
        for kind in ("sequence_walk", "gather"):
            b = table[kind]
            assert bounds[voice][kind] == (round(b.p99) if b.trusted and b.p99 is not None else cont), (row, kind)
        exchange = table["exchange"]
        assert bounds[voice]["exchange"] == (cont if exchange.p99 is None else max(round(exchange.p99), cont)), row
    assert bounds[0] != bounds[1]                     # the rows differ: per row, not one table


def check_an_untrusted_continuation_is_refused() -> None:
    """MUST REJECT: the continuation is every fallback."""
    table = {kind: _TRUSTED for kind in ("continuation", "entry", "sequence_walk", "exchange", "gather")}
    assert reach_bounds(bounds=table, source="t")["continuation"] == 10
    with pytest.raises(AssertionError, match="every other kind's fallback"):
        reach_bounds(bounds={**table, "continuation": replace(_TRUSTED, trusted=False)}, source="t")


def check_a_three_row_read_needs_the_formation() -> None:
    """MUST REJECT: a part's row is its formation's to name."""
    with pytest.raises(AssertionError, match="no formation to name it"):
        reach_bounds_by_voice(artefact=load_register_frame(slice_name="preludes_3v"),
                              scoring=replace(_trio(), formation=None))


def _ledger_and_script():
    scoring = _trio()
    spec = _span(scoring=scoring, grid=SPLIT)
    script = solve_register_script(frame=_frame(), events=(), figurations=[spec], entries=[], episodes=[], grid=SPLIT,
                                   scoring=scoring, total_bars=2, bar_length=BL)
    m4 = {v: {"continuation": 99, "entry": 99, "sequence_walk": 99, "exchange": 99, "gather": 99} for v in range(3)}
    ledger = build_seam_ledger(script=script, events=(), frame=_frame(), scoring=scoring, m4_bounds=m4, bar_length=BL,
                               figurations=[spec], grid=SPLIT)
    return scoring, spec, script, ledger


def check_a_joint_script_proves_its_companion_rows_and_no_house_row() -> None:
    """Every scripted secondary window has its companion_runner row (anchored at the lane's LOW note: the runner is
    above the middle) and its companion_companion row (A2 3); no line_line row in the textured bars; the solved
    script passes the validator."""
    scoring, spec, script, ledger = _ledger_and_script()
    runner_rows = [r for r in ledger if r.pair_class == PAIR_CLASS_COMPANION_RUNNER]
    pair_rows = [r for r in ledger if r.pair_class == PAIR_CLASS_COMPANION_COMPANION]
    assert [(r.bar, r.window) for r in runner_rows] == [(1, 0), (1, 1), (2, 0)] == [(r.bar, r.window) for r in pair_rows]
    for row in runner_rows:
        assert (row.pair, row.runner, row.bound) == ((RUNNER, SECONDARY), RUNNER, 0)
        assert row.anchor == planned_runner_lane(spec=spec, bar=row.bar, w=row.window)[0]
    assert all((r.pair, r.bound) == ((SECONDARY, PRINCIPAL), 3) for r in pair_rows)
    assert not [r for r in ledger if r.pair_class == PAIR_CLASS_LINE_LINE]
    assert not validate_register_plan(ledger=ledger, script=script, frame=_frame(), scoring=scoring, bar_length=BL,
                                      report_only=True)


def check_a_secondary_moved_under_its_floor_is_named_by_the_validator() -> None:
    """MUST REJECT: the middle's LATER window dropped onto the principal -- the companion_companion row at w1 (read off
    `later`) reports it."""
    scoring, _spec, script, ledger = _ledger_and_script()
    principal_later = script.later[(PRINCIPAL, 1, 1)].target
    moved = replace(script, later={**script.later, (SECONDARY, 1, 1): BarWindow(target=principal_later,
                                                                                 lo=principal_later,
                                                                                 hi=principal_later)})
    faults = validate_register_plan(ledger=ledger, script=moved, frame=_frame(), scoring=scoring, bar_length=BL,
                                    report_only=True)
    assert any("companion_companion" in f and "bar 1 w1" in f for f in faults), faults


def check_the_companion_rows_and_the_dp_rows_are_one_predicate() -> None:
    """S2.13's property: for every member the joint node offers at every window, the DP's companion rows pass exactly
    when the ledger's companion rows for that window pass on the same seats."""
    scoring, spec, script, ledger = _ledger_and_script()
    nodes = [n for n in build_dp_spans(frame=_frame(), figurations=[spec], entries=[], episodes=[], grid=SPLIT,
                                       scoring=scoring, bar_length=BL) if n.secondaries]
    checked = 0
    for node in nodes:
        bar, w = node.bars[0], node.chord_window
        rows = [r for r in ledger if r.bar == bar and r.window == w and r.pair_class in (
            PAIR_CLASS_COMPANION_RUNNER, PAIR_CLASS_COMPANION_COMPANION)]
        p = script.bars[PRINCIPAL][bar - 1].target
        principal = p if w == 0 else script.later[(PRINCIPAL, bar, w)].target
        for m in node.candidates[SECONDARY]:
            dp = not [r for r in node.admissible({PRINCIPAL: p, SECONDARY: m}) if r.split()[0] in (
                "companion_runner", "a2")]
            values = {SECONDARY: m, PRINCIPAL: principal}
            ledger_ok = all((values.get(r.pair[0], r.anchor) - values.get(r.pair[1], r.anchor)) >= r.bound
                            for r in rows)
            assert dp == ledger_ok, (bar, w, m, dp, ledger_ok)
            checked += 1
    assert checked > 10


def check_a_secondary_moved_across_the_runners_lane_is_named() -> None:
    """MUST REJECT: the middle's w0 window lifted over the runner's lane low -- the companion_runner row reports it."""
    scoring, spec, script, ledger = _ledger_and_script()
    lane_lo = planned_runner_lane(spec=spec, bar=2, w=0)[0]
    lifted = list(script.bars[SECONDARY])
    lifted[1] = BarWindow(target=lane_lo + 3, lo=lane_lo + 3, hi=lane_lo + 3)
    faults = validate_register_plan(ledger=ledger, script=replace(script, bars={**script.bars,
                                                                              SECONDARY: tuple(lifted)}),
                                    frame=_frame(), scoring=scoring, bar_length=BL, report_only=True)
    assert any("companion_runner" in f and "bar 2 w0" in f for f in faults), faults


def check_a_companion_row_from_another_script_is_refused() -> None:
    """MUST REJECT: a ledger proving a script whose secondary window is absent."""
    scoring, _spec, script, ledger = _ledger_and_script()
    later = {k: v for k, v in script.later.items() if k != (SECONDARY, 1, 1)}
    with pytest.raises(AssertionError, match="the ledger was not built from this script"):
        validate_register_plan(ledger=ledger, script=replace(script, later=later), frame=_frame(), scoring=scoring,
                               bar_length=BL, report_only=True)


def check_the_floor_binds_as_its_ceiling() -> None:
    """The middle runner's floor 1.1 over integer pitches is a gap of 2: the row's bound is the ceiling."""
    scoring = _trio()
    frame = replace(_frame(), pair_floors={**_frame().pair_floors, (0, 1): 1.1})
    spec = _span(scoring=scoring, grid=SPLIT)
    script = solve_register_script(frame=frame, events=(), figurations=[spec], entries=[], episodes=[], grid=SPLIT,
                                   scoring=scoring, total_bars=2, bar_length=BL)
    m4 = {v: {"continuation": 99, "entry": 99, "sequence_walk": 99, "exchange": 99, "gather": 99} for v in range(3)}
    ledger = build_seam_ledger(script=script, events=(), frame=frame, scoring=scoring, m4_bounds=m4, bar_length=BL,
                               figurations=[spec], grid=SPLIT)
    assert {r.bound for r in ledger if r.pair_class == PAIR_CLASS_COMPANION_RUNNER} == {2}


def check_a_companion_runner_row_names_its_runner() -> None:
    """MUST REJECT: an anchored class with no runner or no anchor."""
    with pytest.raises(AssertionError, match="names its runner"):
        SeamRow(kind="order", boundary=Fraction(0), seam_type="continuation", voice=None, pair=(0, 1),
                proof="solver", exit_mode="hull", bound=0, pair_class=PAIR_CLASS_COMPANION_RUNNER, bar=1)
