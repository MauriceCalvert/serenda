"""tools/research/plan_census_ladder: the R4 trace-line parser, the regime mirror, the gate verdict and the per-genre summary.

No compose and no real plan: every `PlanRead` is built from dto_builders DTOs and a trace in HEAD's own line
formats -- the R4 lines written out as register_ladder.py:90-92 and register_driver_step.py:83-84 format them
(inline f-strings, nothing to call), the R1 line built by HEAD's own `register_plan_lines`. The row read off a
live plan is proved against a traced compose (build plan sec 4 step 5), not here.
Falsifiers (E007): a malformed R4 rung or entry line THROWS rather than being skipped; so do rungs out of order,
two entry lines, an entry line naming more or fewer violations than it counts, a regime HEAD traced differently
from the mirror, rungs on a non-script plan, and a gate refusal on a legacy plan.
"""
from __future__ import annotations

import dataclasses
import sys
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan_census_ladder as lad  # noqa: E402
from nvoice_plan_read import DONE, NULL_KEY, TRACE_DECISION, TRACE_REGISTER, PlanRead, Refusal  # noqa: E402
from common.domain import FormalPlan, ResolvedBrief  # noqa: E402
from common.domain_canon_lock import CanonLock  # noqa: E402
from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand, RegisterFrame,  # noqa: E402
                                    RegisterScript)
from common.testing.dto_builders import a_brief, a_figuration_spec, a_plan  # noqa: E402
from planner.register_trace import register_plan_lines  # noqa: E402

SLICE = "fixture_slice"
ENTRY = "R4 Ladder entry: 2 violations -- reach v1 bar 3: 9 > 7 (walk); clearance v0/1 bar 5: 6 < 8"
RUNG_1 = "R4 Ladder rung 1: 1 residual violations -- reach v1 bar 3: 9 > 7 (walk)"
RUNG_2 = "R4 Ladder rung 2: 0 residual violations"
GATE_MESSAGE = "register plan is not provable (gating): ['reach v1 bar 3: 9 > 7 (walk)']"


def _frame(regime: str, floor_exception: str | None = None) -> str:
    """HEAD's own R1 line (register_trace.register_plan_lines), for a two-voice two-bar script."""
    frame = RegisterFrame(home={0: HomeBand(centre=70.0, half_width=6), 1: HomeBand(centre=52.0, half_width=6)},
                          shape={0: "flat", 1: "flat"}, opening={0: 0, 1: 0},
                          apex=ApexSpan(bar_lo=1, bar_hi=2, midi_by_voice={0: 81, 1: 60}),
                          gather=GatherSpec(bars_from_end=0, target_by_voice={0: 70, 1: 52}), home_shift=None)
    script = RegisterScript(bars={0: (BarWindow(target=70, lo=64, hi=76),) * 2,
                                  1: (BarWindow(target=52, lo=46, hi=58),) * 2}, events=())
    return register_plan_lines(script=script, frame=frame, bar_length=Fraction(1), violations=(), regime=regime,
                               floor_exception=floor_exception)[0]


def _brief(*, register_slice: str = SLICE, canon: CanonLock | None = None) -> ResolvedBrief:
    return dataclasses.replace(a_brief(genre="prelude", home_key="Dm", metre=(3, 4)),
                               register_slice=register_slice, canon=canon)


def _script_plan() -> FormalPlan:
    return a_plan(figurations=[a_figuration_spec()])


def _read(*, brief: ResolvedBrief | None = None, plan: FormalPlan | None = None, stage: str = DONE,
          refusal: Refusal | None = None, lines: tuple[str, ...] = (), genre: str = "prelude",
          seed: int = 3) -> PlanRead:
    return PlanRead(genre=genre, seed=seed, home_key=None, stage_reached=stage, refusal=refusal, brief=brief,
                    scoring=None, model=None, pair=None, plan=plan,
                    trace=tuple((TRACE_REGISTER, line) for line in lines))


def _refusal(*, stage: str, message: str) -> Refusal:
    return Refusal(stage=stage, type="AssertionError", message_first_line=message, raised_at="src/x.py:1")


def _row(read: PlanRead) -> dict[str, object]:
    rows = lad.measure(read)
    assert len(rows) == 1, "one row per plan"
    return rows[0]


# -- the trace-line parser ----------------------------------------------------------------------------------------

def check_rung_lines_read_as_rung_and_residual_in_firing_order() -> None:
    trace = ((TRACE_REGISTER, ENTRY), (TRACE_REGISTER, RUNG_1), (TRACE_REGISTER, RUNG_2))
    assert lad.rungs(trace) == [{"rung": 1, "residual": 1}, {"rung": 2, "residual": 0}]
    assert lad.entry_violations(trace) == 2


def check_no_ladder_lines_read_as_no_rungs_and_no_entry() -> None:
    trace = ((TRACE_REGISTER, _frame("script")), (TRACE_REGISTER, "R2 Register bar 1: v0=(70,64,76)"))
    assert (lad.rungs(trace), lad.entry_violations(trace), lad.traced_regime(trace)) == ([], None, "script")
    assert lad.entry_list(trace) == []


def check_the_entry_line_names_its_violations_in_order() -> None:
    assert lad.entry_list(((TRACE_REGISTER, ENTRY),)) == ["reach v1 bar 3: 9 > 7 (walk)",
                                                          "clearance v0/1 bar 5: 6 < 8"]


@pytest.mark.parametrize("line", [
    "R4 Ladder entry: 3 violations -- reach v1 bar 3: 9 > 7 (walk); clearance v0/1 bar 5: 6 < 8",
    "R4 Ladder entry: 1 violations",
])
def check_an_entry_line_naming_fewer_or_more_than_its_count_throws(line: str) -> None:
    with pytest.raises(AssertionError, match="violations and names"):
        lad.entry_list(((TRACE_REGISTER, line),))


def check_the_frame_line_reads_with_a_floor_exception_stamped() -> None:
    line = _frame("legacy", floor_exception="fixture_ruling")
    assert line.endswith("| floor_exception fixture_ruling"), "the fixture is HEAD's stamped form"
    assert lad.traced_regime(((TRACE_REGISTER, line),)) == "legacy"


def check_a_decision_channel_line_is_never_read() -> None:
    assert lad.rungs(((TRACE_DECISION, RUNG_1),)) == []
    assert lad.entry_violations(((TRACE_DECISION, "R4 Ladder entry: nonsense"),)) is None


@pytest.mark.parametrize("line", [
    "R4 Ladder rung one: 1 residual violations",
    "R4 Ladder rung 1: residual violations",
    "R4 Ladder rung 1: 1 residuals",
    "R4 Ladder rung 1 1 residual violations",
    "R4 Ladder rung 1: 1 residual violations; reach v1 bar 3",
    "R4 Ladder rung -1: 1 residual violations",
])
def check_a_malformed_rung_line_throws(line: str) -> None:
    with pytest.raises(AssertionError, match="does not read as"):
        lad.rungs(((TRACE_REGISTER, line),))


@pytest.mark.parametrize("line", ["R4 Ladder entry: two violations", "R4 Ladder entry: 2 violation -- x",
                                  "R4 Ladder entry 2 violations"])
def check_a_malformed_entry_line_throws(line: str) -> None:
    with pytest.raises(AssertionError, match="does not read as"):
        lad.entry_violations(((TRACE_REGISTER, line),))


def check_a_malformed_frame_line_throws() -> None:
    with pytest.raises(AssertionError, match="does not read as"):
        lad.traced_regime(((TRACE_REGISTER, "R1 Register frame script: home v0=70.0+/-6"),))


def check_rungs_out_of_order_throw() -> None:
    trace = ((TRACE_REGISTER, RUNG_1), (TRACE_REGISTER, RUNG_1.replace("rung 1", "rung 3")))
    with pytest.raises(AssertionError, match="not 1, 2"):
        lad.rungs(trace)


def check_two_entry_lines_in_one_plan_throw() -> None:
    with pytest.raises(AssertionError, match="traced 2"):
        lad.entry_violations(((TRACE_REGISTER, ENTRY), (TRACE_REGISTER, ENTRY)))


# -- the regime, from fixture plans --------------------------------------------------------------------------------

@pytest.mark.parametrize(("brief", "plan", "expected"), [
    (_brief(), _script_plan(), lad.REGIME_SCRIPT),                       # a slice and figuration spans
    (_brief(), a_plan(), lad.REGIME_LEGACY),                             # a slice, entries only (the invention)
    (_brief(register_slice=""), _script_plan(), lad.REGIME_NONE),        # no slice: no register plan at all
    (_brief(register_slice=""), None, lad.REGIME_NONE),                  # ... decided before any plan is built
    (_brief(canon=CanonLock(distance_bars=2, interval_semitones=-12)), _script_plan(), lad.REGIME_LEGACY),
    (_brief(), None, None),                                              # a slice, but the plan was never built
    (None, None, None),                                                  # refused at resolve
])
def check_the_regime_follows_run_register_plans_branches(brief: ResolvedBrief | None, plan: FormalPlan | None,
                                                          expected: str | None) -> None:
    assert lad.regime(_read(brief=brief, plan=plan)) == expected


def check_a_regime_head_traced_differently_is_refused() -> None:
    with pytest.raises(AssertionError, match="HEAD traced regime 'legacy'"):
        lad.measure(_read(brief=_brief(), plan=_script_plan(), lines=(_frame("legacy"),)))


def check_rungs_on_a_legacy_plan_are_refused() -> None:
    with pytest.raises(AssertionError, match="rungs fired on regime 'legacy'"):
        lad.measure(_read(brief=_brief(), plan=a_plan(), lines=(ENTRY, RUNG_1)))


def check_rungs_with_no_entry_line_are_refused() -> None:
    with pytest.raises(AssertionError, match="with entry None"):
        lad.measure(_read(brief=_brief(), plan=_script_plan(), lines=(RUNG_1, RUNG_2)))


def check_a_gate_refusal_on_a_legacy_plan_is_refused() -> None:
    read = _read(brief=_brief(), plan=a_plan(), stage="register", refusal=_refusal(stage="register",
                                                                                   message=GATE_MESSAGE))
    with pytest.raises(AssertionError, match="the gate refused a 'legacy' plan"):
        lad.measure(read)


# -- the rows ------------------------------------------------------------------------------------------------------

def check_a_script_plan_the_ladder_cleared_passes_with_its_rungs() -> None:
    row = _row(_read(brief=_brief(), plan=_script_plan(), lines=(ENTRY, RUNG_1, RUNG_2, _frame("script"))))
    assert row == {"genre": "prelude", "seed": 3, "key": "Dm", "metre": "3/4", "regime": "script",
                   "stage_reached": DONE, "refusal": None, "entry_violations": 2,
                   "rungs": [{"rung": 1, "residual": 1}, {"rung": 2, "residual": 0}], "gate": "passed"}


def check_a_script_plan_with_nothing_to_clear_passes_with_zero_entries() -> None:
    row = _row(_read(brief=_brief(), plan=_script_plan(), lines=(_frame("script"),)))
    assert (row["entry_violations"], row["rungs"], row["gate"]) == (0, [], lad.GATE_PASSED)


def check_the_gate_refusal_is_a_row_with_its_refusal_record() -> None:
    refusal = _refusal(stage="register", message=GATE_MESSAGE)
    lines = (ENTRY,) + tuple(f"R4 Ladder rung {k}: 1 residual violations -- x" for k in range(1, 5))
    row = _row(_read(brief=_brief(), plan=_script_plan(), stage="register", refusal=refusal, lines=lines))
    assert (row["stage_reached"], row["gate"], row["entry_violations"]) == ("register", lad.GATE_REFUSED, 2)
    assert row["refusal"] == {"stage": "register", "type": "AssertionError", "message_first_line": GATE_MESSAGE,
                              "raised_at": "src/x.py:1"}
    assert [r["rung"] for r in row["rungs"]] == [1, 2, 3, 4]


def check_a_register_refusal_elsewhere_than_the_gate_has_no_gate_verdict() -> None:
    refusal = _refusal(stage="register", message="register plan infeasible: subject admits no placement")
    row = _row(_read(brief=_brief(), plan=_script_plan(), stage="register", refusal=refusal, lines=(ENTRY,)))
    assert (row["gate"], row["entry_violations"]) == (None, 2)
    row = _row(_read(brief=_brief(), plan=_script_plan(), stage="register", refusal=refusal))
    assert row["entry_violations"] is None, "a refusal before the gate never proves the entry point was passed"


def check_a_legacy_plan_reports_its_would_fire_count_without_firing() -> None:
    row = _row(_read(brief=_brief(), plan=a_plan(), lines=(ENTRY, _frame("legacy")), genre="invention"))
    assert (row["regime"], row["gate"], row["entry_violations"], row["rungs"]) == ("legacy", "report_only", 2, [])


def check_a_plan_with_no_register_plan_has_no_gate_and_no_entry() -> None:
    row = _row(_read(brief=_brief(register_slice=""), plan=_script_plan(), genre="prelude_arch"))
    assert (row["regime"], row["gate"], row["entry_violations"]) == ("none", None, None)


def check_the_canon_path_is_report_only_with_no_entry() -> None:
    brief = _brief(canon=CanonLock(distance_bars=2, interval_semitones=-12))
    row = _row(_read(brief=brief, plan=_script_plan(), lines=(_frame("legacy"),)))
    assert (row["regime"], row["gate"], row["entry_violations"]) == ("legacy", "report_only", None)


def check_a_plan_stage_refusal_still_gives_a_row() -> None:
    row = _row(_read(brief=_brief(), stage="plan", refusal=_refusal(stage="plan", message="no cadence fits")))
    assert (row["key"], row["metre"], row["regime"], row["gate"], row["entry_violations"], row["rungs"]) == (
        "Dm", "3/4", None, None, None, [])
    assert row["refusal"]["stage"] == "plan"


def check_a_resolve_refusal_row_carries_the_asked_key() -> None:
    read = dataclasses.replace(_read(stage="resolve", refusal=_refusal(stage="resolve", message="bad")),
                               home_key="G")
    row = _row(read)
    assert (row["key"], row["metre"], row["regime"], row["gate"]) == ("G", None, None, None)


def check_the_rows_are_yaml_safe() -> None:
    rows = lad.measure(_read(brief=_brief(), plan=_script_plan(), lines=(ENTRY, RUNG_1, RUNG_2)))
    assert yaml.safe_load(yaml.safe_dump(rows, sort_keys=False)) == rows


# -- the summary ---------------------------------------------------------------------------------------------------

def check_the_summary_counts_per_genre_in_row_order() -> None:
    gate_refusal = _refusal(stage="register", message=GATE_MESSAGE)
    four = (ENTRY,) + tuple(f"R4 Ladder rung {k}: 1 residual violations -- x" for k in range(1, 5))
    rows = [*lad.measure(_read(brief=_brief(), plan=_script_plan(), lines=(ENTRY, RUNG_1, RUNG_2), seed=1)),
            *lad.measure(_read(brief=_brief(), plan=a_plan(), lines=(ENTRY,), genre="invention", seed=1000)),
            *lad.measure(_read(brief=_brief(), plan=_script_plan(), seed=2)),
            *lad.measure(_read(brief=_brief(), plan=_script_plan(), stage="register", refusal=gate_refusal,
                               lines=four, seed=4))]
    summary = lad.summarise(rows)
    assert list(summary["per_genre"]) == ["prelude", "invention"]
    prelude = summary["per_genre"]["prelude"]
    assert prelude == {"plans": 3, "stage_reached": {"done": 2, "register": 1}, "regime": {"script": 3},
                       "gate": {"passed": 2, "refused": 1}, "refused_seeds": [4], "refusal_sites": {"src/x.py:1": 1},
                       "entry_plans": 2, "entry_violations_total": 4, "fired_seeds": [1, 4], "rung_firings": 6,
                       "cleared_at_rung": {2: 1}}
    invention = summary["per_genre"]["invention"]
    assert (invention["gate"], invention["entry_plans"], invention["rung_firings"]) == ({"report_only": 1}, 1, 0)
    assert yaml.safe_load(yaml.safe_dump(summary, sort_keys=False)) == summary


def check_a_null_value_is_counted_under_the_null_key() -> None:
    rows = lad.measure(_read(brief=_brief(register_slice=""), plan=_script_plan()))
    assert lad.summarise(rows)["per_genre"]["prelude"]["gate"] == {NULL_KEY: 1}


def check_the_item_is_exposed_under_its_artefact() -> None:
    assert [(item.artefact, item.measure, item.summarise) for item in lad.ITEMS] == [
        ("ladder.yaml", lad.measure, lad.summarise)]
