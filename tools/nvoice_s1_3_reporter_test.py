"""tools/nvoice_s1_3_{plan,reporter}: S1.3's dark reporter -- its landed precondition, the S13 walk span (HEAD's own,
A1 composed) and the render-set diagnostic, its refusal record, its row parsing and move class, the head-set parity
check, its census (i) cross-check and its totals, and one real plan end to end.

Hand-built inputs throughout, except the smoke test: ONE plan of the census registration's referent genre (read from
the registration, never named: M010), planned in process and measured whole. Its SHAPE is asserted -- both parity
tests hold on every window, S13 seats from HEAD's own set, HEAD's re-solve is the plan's (asserted inside the plan
layer) -- never a measured number (E008). Once B1 lands the smoke test must be flipped to assert the landed refusal,
the S1.1a precedent. Falsifiers (E007): a chain whose walk spans already name an A1 row ("S1.3 has landed"), a walk
span without C29's apex hook, a solver refusal that is not the empty-admissible one, a malformed A1 row, a malformed or
duplicated census (i) row, a plan filter or approved plan outside the population, and a cross-check that disagrees
with the census are each REFUSED or reported as a mismatch.
"""
from __future__ import annotations

import dataclasses
import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_s1_3_plan as plan_layer  # noqa: E402
import nvoice_s1_3_reporter as reporter  # noqa: E402
from nvoice_plan_read import DONE, plan_read  # noqa: E402
from common.domain import GestureCell, Instrument, Scoring  # noqa: E402
from common.testing.dto_builders import (a_figuration_spec, a_grid, a_instrument, a_plan, a_scoring, a_slot,  # noqa: E402
                                         a_variant)
from common.voice_layout import from_scoring  # noqa: E402
from planner.register_principal_clearance import principal_runner_hook, runner_roots  # noqa: E402
from planner.register_script_costs import (_DEFAULT_REACH, DPSpan, seat_windows, voice_candidates,  # noqa: E402
                                           walk_home_centre)
from planner.register_script_solve import solve_placements  # noqa: E402
from register.span_frame import span_roles  # noqa: E402

GENRE = "fixture_genre"
A1_ROW = "principal_runner v1/v0 bar 1 w0"
APEX_ROW = "apex_supremacy v1 bar 1"
CELL = GestureCell(intervals=(1, 1), durations=(Fraction(1, 4),) * 3)


def _span(cands: tuple[int, ...], *, rows: tuple[str, ...] = (), bar: int = 1) -> DPSpan:
    """A one-bar walk span on v1 whose hook fails *rows* on every seat (() = admits every seat)."""
    return DPSpan(bars=(bar,), voices=(1,), candidates={1: cands}, home_seat={1: cands[0]},
                  window={1: {seat: (seat - 3, seat + 3) for seat in cands}}, admissible=lambda seats: rows)


def _walk(*, fig_target: int, walk_hand: Instrument | None = None) -> tuple[plan_layer.WalkBar, Scoring]:
    """One soprano-led spun bar over a C chord, the figure planned at *fig_target*, the walk on v1."""
    base = a_scoring()
    scoring = base if walk_hand is None else dataclasses.replace(
        base, assignments={0: base.assignments[0], 1: walk_hand})
    spec = dataclasses.replace(a_figuration_spec(start_bar=1, bars=1, gait_variant=a_variant(
        register_targets=(fig_target,))), spun_cell=CELL, figure_family="spun_gesture")
    roles = span_roles(spec=spec, layout=from_scoring(scoring=scoring))
    runners = runner_roots(spec=spec, roles=roles, scoring=scoring, grid=a_grid(), bar_length=Fraction(1))
    return plan_layer.WalkBar(spec=spec, roles=roles, slot=a_slot(), runners=runners, n_windows=1), scoring


# -- the landed precondition -----------------------------------------------------------------------------------------

def check_a_pre_s1_3_chain_passes_the_precondition() -> None:
    """HEAD's walk hooks name no A1 row (the apex's are fine); a bar outside the walks is never read."""
    plan_layer.assert_not_landed(head=[_span((48, 60), rows=(APEX_ROW,)), _span((60,), rows=(A1_ROW,), bar=2)],
                                 walks={1: None})


def check_a_chain_already_naming_an_a1_row_is_refused() -> None:
    with pytest.raises(AssertionError, match="S1.3 has landed.*name A1 rows"):
        plan_layer.assert_not_landed(head=[_span((48, 60), rows=(A1_ROW,))], walks={1: None})


# -- the S13 span and the render-set diagnostic ----------------------------------------------------------------------

def check_the_s13_span_is_heads_own_with_a1_composed_after_the_apex() -> None:
    """Candidates, home and windows untouched; the node's rows are HEAD's apex rows, then A1's."""
    walk, scoring = _walk(fig_target=60)
    head = DPSpan(bars=(1,), voices=(1,), candidates={1: (48, 60)}, home_seat={1: 52},
                  window={1: {48: (45, 51), 60: (57, 62)}}, admissible=lambda s: (APEX_ROW,) if s[1] == 48 else ())
    got = plan_layer.s13_span(head, walk, plan=a_plan(harmonic_grid=a_grid()), scoring=scoring)
    assert (got.candidates, got.home_seat, got.window) == (head.candidates, head.home_seat, head.window)
    assert got.admissible({1: 60}) == (A1_ROW,) and got.admissible({1: 48}) == (APEX_ROW,)


def check_a_walk_span_without_the_apex_hook_is_refused() -> None:
    """Must-reject: HEAD's walk span always carries C29's hook; one without it is not `_figuration_bars`' shape."""
    walk, scoring = _walk(fig_target=60)
    bare = dataclasses.replace(_span((48, 60)), admissible=None)
    with pytest.raises(AssertionError, match="under C29's apex hook"):
        plan_layer.s13_span(bare, walk, plan=a_plan(harmonic_grid=a_grid()), scoring=scoring)


def check_the_render_set_diagnostic_is_the_render_seat_set() -> None:
    """The render's compass set on the walk hand (C at 36, 48, 60), windowed at the walk's reach, the home clamped by
    `voice_candidates`' own clamp -- a strict superset of HEAD's reach-window set (48 alone here)."""
    walk, scoring = _walk(fig_target=72)
    cands, home, windows = plan_layer.render_set_walk(walk, bar=1, scoring=scoring)
    assert cands == (36, 48, 60) and windows == seat_windows(candidates=cands, reach=_DEFAULT_REACH,
                                                             inst=scoring.assignments[1])
    head, _home, _windows = voice_candidates(voice=1, home_centre=walk_home_centre(roles=walk.roles),
                                             reach=_DEFAULT_REACH, frame_key="C", scoring=scoring)
    assert set(head) < set(cands) and min(cands) <= home <= max(cands)
    walk, scoring = _walk(fig_target=72, walk_hand=a_instrument(name="lh", sounding_low=55, sounding_high=77))
    assert walk_home_centre(roles=walk.roles) < 60, "fixture: the walk home lies under the set"
    assert plan_layer.render_set_walk(walk, bar=1, scoring=scoring)[:2] == ((60, 72), 60)


def check_head_set_a1_empty_is_heads_set_failing_where_the_render_set_clears() -> None:
    """Under a figure rooted on 60: HEAD's (60,) holds no clearing seat and the render set's 48 clears -- counted;
    HEAD's (48,) clears, and a render set as empty of clearing seats as HEAD's is not the widening's parity."""
    walk, scoring = _walk(fig_target=60)
    a1 = principal_runner_hook(spec=walk.spec, roles=walk.roles, scoring=scoring, bar=1, grid=a_grid(),
                               bar_length=Fraction(1), runners=walk.runners)
    assert plan_layer.a1_empty(a1, voice=1, bar=1, w=0, head=(60,), render=(36, 48, 60)) is True
    assert plan_layer.a1_empty(a1, voice=1, bar=1, w=0, head=(48,), render=(36, 48, 60)) is False
    assert plan_layer.a1_empty(a1, voice=1, bar=1, w=0, head=(60,), render=(60,)) is False


# -- the refusal record ----------------------------------------------------------------------------------------------

def _raised(spans: tuple[DPSpan, ...]) -> AssertionError:
    with pytest.raises(AssertionError) as info:
        solve_placements(spans)
    return info.value


def check_a_refusal_records_every_span_the_hooks_empty() -> None:
    """The solver names the first empty span; the record names both, each with the rows its nodes fail."""
    spans = (_span((48,)), _span((48, 60), rows=(A1_ROW,), bar=2),
             _span((36,), rows=("apex_supremacy v1 bar 3",), bar=3))
    got = plan_layer.refusal_record(spans, _raised(spans))
    assert got["spans"] == [{"bars": [2], "rows": [A1_ROW]}, {"bars": [3], "rows": ["apex_supremacy v1 bar 3"]}]
    assert got["raised_at"].startswith("src/planner/register_script_solve.py:")
    assert "bars (2,) have NO admissible seat" in got["message_first_line"]


def check_a_refusal_that_is_not_the_empty_admissible_one_is_refused() -> None:
    """Must-reject: an AssertionError that names no span the hooks empty is a defect, never a count."""
    raised = _raised((_span((48,), rows=(A1_ROW,)),))
    with pytest.raises(AssertionError, match="a defect, never a count"):
        plan_layer.refusal_record((_span((48,)),), raised)


# -- the rows --------------------------------------------------------------------------------------------------------

def check_an_a1_verdict_reads_as_its_windows() -> None:
    assert plan_layer.a1_failed_windows(("principal_runner v1/v0 bar 7 w0", "principal_runner v1/v0 bar 7 w1"),
                                        bar=7) == {0, 1}
    assert plan_layer.a1_failed_windows((), bar=7) == set()


@pytest.mark.parametrize("row", ["apex_supremacy v1 bar 7", "principal_runner v1/v0 bar 8 w0",
                                 "principal_runner v1 bar 7 w0", "principal_runner v1/v0 bar 7 w0 (gap 3)"])
def check_a_malformed_a1_row_is_refused(row: str) -> None:
    with pytest.raises(AssertionError, match="does not read as"):
        plan_layer.a1_failed_windows((row,), bar=7)


@pytest.mark.parametrize(("args", "expected"), [
    (dict(w=0, lane_moved=False, head_passes_a1=False), None),        # unmoved: no class
    (dict(w=1, lane_moved=True, head_passes_a1=False), plan_layer.DERIVED),
    (dict(w=0, lane_moved=True, head_passes_a1=False), plan_layer.A1_SOURCE),
    (dict(w=0, lane_moved=True, head_passes_a1=True), plan_layer.CONTINUITY),
])
def check_the_move_class_reads_down_the_chain(args: dict[str, object], expected: str | None) -> None:
    assert plan_layer.move_class(**args) == expected


# -- the census (i) cross-check --------------------------------------------------------------------------------------

def _census(bar: int, cls: str, *, window: int = 0, head_seat: int = 45) -> dict[str, object]:
    return {"genre": GENRE, "seed": 1, "bar": bar, "window": window, "class": cls, "head_seat": head_seat}


def _row(bar: int, cls: str | None, *, s13: int = 45, window: int = 0) -> dict[str, object]:
    return {"genre": GENRE, "seed": 1, "bar": bar, "window": window, "class": cls, "s13_seat": s13}


CENSUS = [_census(2, "reoctave"), _census(3, "kept"), _census(3, "reoctave", window=1, head_seat=72),
          _census(4, "kept")]


def check_the_cross_check_matches_census_i() -> None:
    """a1_source on exactly census (i)'s w=0 re-octaves, at its seat; a w=1 re-octave is not a first window."""
    got = reporter.cross_check([_row(2, "a1_source"), _row(3, None), _row(4, "continuity")],
                               reporter.census_windows(CENSUS), refused=[])
    assert got["verdict"] == reporter.MATCH and got["a1_source"] == [[GENRE, 1, 2]]


@pytest.mark.parametrize(("rows", "refused", "field", "value"), [
    ([_row(2, None), _row(3, None)], [], "missing", [[GENRE, 1, 2]]),
    ([_row(2, "a1_source"), _row(3, "a1_source")], [], "extra", [[GENRE, 1, 3]]),
    ([_row(2, "a1_source", s13=33)], [], "s13_seat_mismatch",
     [{"window": [GENRE, 1, 2], "s13_seat": 33, "census_head_seat": 45}]),
    ([_row(2, "a1_source")], [(GENRE, 1, 4)], "s13_refused", [[GENRE, 1, 4]]),
])
def check_a_cross_check_that_disagrees_with_census_i_is_a_mismatch(rows: list[dict[str, object]],
                                                                     refused: list[tuple[str, int, int]],
                                                                     field: str, value: object) -> None:
    got = reporter.cross_check(rows, reporter.census_windows(CENSUS), refused=refused)
    assert got["verdict"] == reporter.MISMATCH and got[field] == value


@pytest.mark.parametrize("rows", [
    [{k: v for k, v in _census(2, "reoctave").items() if k != "head_seat"}],
    [_census(2, "shifted")],
    [_census(2, "kept"), _census(2, "reoctave")],
])
def check_a_malformed_census_row_is_refused(rows: list[dict[str, object]]) -> None:
    with pytest.raises(AssertionError, match="census \\(i\\)"):
        reporter.census_windows(rows)


# -- the arguments and the totals ------------------------------------------------------------------------------------

def check_a_plan_argument_reads_as_genre_and_seeds() -> None:
    assert reporter.plan_seeds("g:1,20") == ("g", (1, 20))
    for text in ("g", "g:", ":1", "g:1,x"):
        with pytest.raises(AssertionError, match="is not `genre:seed"):
            reporter.plan_seeds(text)


def check_a_plan_or_an_approved_seed_outside_the_population_is_refused() -> None:
    with pytest.raises(AssertionError, match="are not plans of the census population"):
        reporter.population([(GENRE, (1,))])
    with pytest.raises(AssertionError, match="are not plans of the census population"):
        reporter.approved_plans(GENRE, (1,), [])


def _plan(seed: int, *, refused: str | None = None, approved: bool = False, entry: str | None = None,
          floors: dict[str, int] | None = None) -> dict[str, object]:
    """One plan's summary: *refused* / *entry* name the solve that refused / entered the ladder."""
    floor = {name: 45 for name in plan_layer.SOLVES} | (floors or {})
    return {"genre": GENRE, "seed": seed, "stage_reached": DONE, "p4_approved": approved,
            "refusals": {name: {"spans": [{"bars": [5], "rows": [A1_ROW]}]} if name == refused else None
                         for name in plan_layer.SOLVES},
            "ladder_entry": {name: name == entry for name in plan_layer.SOLVES},
            "body_floor": {**floor, "stamped": 45},
            "floor_changed": {name: floor[name] != floor[plan_layer.HEAD] for name in plan_layer.SOLVES[1:]}}


def _window(seed: int, cls: str | None, **extra: object) -> dict[str, object]:
    base = {"genre": GENRE, "seed": seed, "bar": 2, "window": 0, "class": cls, "s13_moved": cls is not None,
            "s13_sounding_moved": cls == plan_layer.CONTINUITY, "lane_only": cls == plan_layer.A1_SOURCE,
            "head_set_a1_empty": False, "fig_parity": True, "render_pick_is_lane": True}
    return base | {f"{name}_{column}": False for name in plan_layer.DIAGNOSTICS
                   for column in ("moved", "sounding_moved", "edge")} | extra


def check_the_totals_name_s13s_moves_refusals_entries_floors_and_the_diagnostics() -> None:
    per_plan = [_plan(1, refused=plan_layer.S13, approved=True), _plan(2, entry=plan_layer.S13, floors={"s13": 42}),
                _plan(4, approved=True, refused=plan_layer.SET13, floors={"set": 47}),
                {"genre": GENRE, "seed": 3, "stage_reached": "plan", "p4_approved": False}]
    rows = [_window(1, None, set_moved=True, set_edge=True), _window(2, plan_layer.A1_SOURCE),
            _window(2, plan_layer.CONTINUITY, fig_parity=False, head_set_a1_empty=True),
            _window(4, None, set_moved=True, set_sounding_moved=True, set13_moved=True)]
    got = reporter.totals(per_plan, rows)
    s13, diag = got[plan_layer.S13], got["diagnostic"]
    assert got["head_refused"] == [[GENRE, 3]] and got["spun_windows"] == 4
    assert s13["classes"] == {"a1_source": 1, "continuity": 1, "derived": 0}
    assert (s13["moved"], s13["lane_only"], s13["sounding_moved"]) == (2, 1, [[GENRE, 2, 2, 0]])
    assert s13["refusals_on_p4_approved"][0]["spans"] == [{"bars": [5], "rows": [A1_ROW]}]
    assert reporter.refused_bars(per_plan, plan_layer.S13) == [(GENRE, 1, 5)]
    assert s13["ladder_entries"] == [[GENRE, 2]] and [f["seed"] for f in s13["body_floor_changed"]] == [2]
    assert (s13["plans_touched"], s13["p4_approved_touched"]) == ([[GENRE, 2]], [])
    assert got["head_set_a1_empty"] == [[GENRE, 2, 2, 0]] and got["fig_parity_failed"] == [[GENRE, 2, 2, 0]]
    assert (diag[plan_layer.SET]["moved"], diag[plan_layer.SET]["edge"], diag[plan_layer.SET13]["moved"]) == (2, 1, 1)
    assert diag[plan_layer.SET]["p4_approved_touched"] == [[GENRE, 1], [GENRE, 4]]
    assert [f["seed"] for f in diag[plan_layer.SET]["body_floor_changed"]] == [4]
    assert [r["seed"] for r in diag[plan_layer.SET13]["refusals_on_p4_approved"]] == [4]


# -- one real plan ---------------------------------------------------------------------------------------------------

def check_one_real_plan_measures_whole_with_both_parities_holding() -> None:
    """The census referent genre's first referent seed: HEAD's re-solve is the plan's and S13 seats from HEAD's set
    (both asserted by the plan layer), the runner roots are the render's figure seats and S13's render pick is its
    lane on every window, and the summary carries every solve. S1.3 has not landed, so the precondition passes."""
    reg = reporter.census.registration(reporter.CENSUS_TOPIC)
    read = plan_read(reg.referent_genre, reg.referent_seeds[0], None)
    summary, rows = plan_layer.measure_plan(read, approved=True)
    assert summary["stage_reached"] == DONE and rows and set(summary["refusals"]) == set(plan_layer.SOLVES)
    assert all(row["fig_parity"] for row in rows)
    assert all(row["render_pick_is_lane"] in (True, None) for row in rows)
    assert all(row["class"] in (None, *plan_layer.CLASSES) for row in rows)
    assert summary["spun_windows"] == len(rows)
