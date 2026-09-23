"""tools/plan_census_candidates: census item (vii), the S1.5a and S1.5b candidate lists.

No compose: figuration spans, the scoring and the VM ResolvedPlan are hand-built (dto_builders and HEAD's own
`build_resolved_plan`). The holder class is checked against `draw_companion` on a Locus written out by hand, at
a span start whose stream index falls on the spread's first drone slot, so a wrong Locus cannot pass.
Falsifiers (E007): a pedal span with no SpanRecipe, a cell-less span the VM delegates to the spun engine,
overlapping spans, a pedal on a Form with no VM route, a device_schedule plan off the VM, and a row of unknown
kind are each REFUSED.

PRIVATE READ: `realizer.realize_plan._VM_PEDAL_FAMILY`, the family `build_resolved_plan` claims as a pedal span.
"""
from __future__ import annotations

import dataclasses
import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan_census_candidates as cand  # noqa: E402
from nvoice_plan_read import DONE, PlanRead  # noqa: E402
from common.domain import FigurationSpec, GestureCell  # noqa: E402
from common.testing.dto_builders import a_brief, a_figuration_spec, a_grid, a_plan, a_scoring  # noqa: E402
from composition_model import get_model  # noqa: E402
from composition_model.device_schedule_texture import SEQUENCE_APPLIED_FAMILY, SEQUENCE_DEFAULT_FAMILY  # noqa: E402
from realizer.realize_companion_draw import draw_companion  # noqa: E402
from realizer.realize_context import Locus  # noqa: E402
from realizer.realize_plan import _VM_PEDAL_FAMILY, build_resolved_plan  # noqa: E402

S, B = "soprano", "bass"
_E = Fraction(1, 8)
CELL = GestureCell(intervals=(1, 1), durations=(_E, _E, _E))
OTHER_CELL = GestureCell(intervals=(-1, 2), durations=(_E, _E, _E))
SUBDIVISION = 4


def _spun(start: int, bars: int, *, role: str = S, key: str = "C", cell: GestureCell = CELL,
          family: str = SEQUENCE_DEFAULT_FAMILY, develop: str | None = None) -> FigurationSpec:
    return dataclasses.replace(a_figuration_spec(start_bar=start, bars=bars, from_key=key, lead_role=role),
                               spun_cell=cell, figure_family=family, spun_develop=develop)


def _pedal(start: int, bars: int, *, companion: str | None = None) -> FigurationSpec:
    return dataclasses.replace(a_figuration_spec(start_bar=start, bars=bars), figure_family=_VM_PEDAL_FAMILY,
                               companion=companion)


def _holders(figs: list[FigurationSpec], resolved_from: list[FigurationSpec] | None = None) -> list[dict]:
    resolved = build_resolved_plan(figurations=tuple(figs if resolved_from is None else resolved_from), recipes={},
                                   base_subdivision=SUBDIVISION)
    return cand.holder_rows(pairs=cand.pedal_after_spun(figs), resolved=resolved, scoring=a_scoring(),
                            metre=(4, 4), harmonic_grid=a_grid())


def _read(figs: list[FigurationSpec], *, model: str = "imitative", stage: str = DONE) -> PlanRead:
    return PlanRead(genre="fixture", seed=7, home_key=None, stage_reached=stage, refusal=None, brief=a_brief(),
                    scoring=a_scoring(), model=get_model(model), pair=None, plan=a_plan(figurations=figs), trace=())


# --- S1.5a: starts inside a tenure --------------------------------------------------------------------------------

def check_a_start_inside_a_tenure_is_listed_and_a_start_at_a_swap_is_not() -> None:
    figs = [_spun(1, 2), _spun(3, 2, key="G"), _spun(5, 2, role=B, key="G"),
            _spun(7, 1, role=B, key="G", family=SEQUENCE_APPLIED_FAMILY)]
    rows = cand.tenure_starts(figurations=figs, scoring=a_scoring())
    assert [(r["bar"], r["prev_span_start"], r["fig_voice"], r["cause"], r["suspension_span"]) for r in rows] == [
        (3, 1, 0, ["key_seam"], False), (7, 5, 1, ["family"], True)], "bar 5 is the swap: not inside a tenure"
    assert (rows[0]["from_key_prev"], rows[0]["from_key"]) == ("C", "G")


def check_the_cause_names_every_change_and_otherwise_the_block_seam() -> None:
    figs = [_spun(1, 2), _spun(3, 1, develop="descend", cell=OTHER_CELL), _spun(4, 1, develop="descend",
                                                                             cell=OTHER_CELL)]
    rows = cand.tenure_starts(figurations=figs, scoring=a_scoring())
    assert [(r["bar"], r["cause"]) for r in rows] == [(3, ["develop", "cell"]), (4, [cand.BLOCK_SEAM])]


def check_a_spun_start_after_a_gap_or_a_pedal_is_outside_a_tenure() -> None:
    figs = [_spun(1, 2), _pedal(3, 1), _spun(4, 2), _spun(8, 1)]   # bars 6-7: a cadence, no span
    assert cand.tenure_starts(figurations=figs, scoring=a_scoring()) == []


def check_overlapping_spans_are_refused() -> None:
    with pytest.raises(AssertionError, match=r"overlap at bars \[2\]"):
        cand.spun_by_bar([_spun(1, 2), _spun(2, 2)])


# --- S1.5b: first pedal bars after a spun span --------------------------------------------------------------------

def check_a_pedal_after_spun_is_listed_and_a_pedal_after_pedal_is_not() -> None:
    figs = [_spun(1, 2), _pedal(3, 2), _pedal(5, 1), _spun(6, 1), _pedal(7, 1)]
    assert [(p.start_bar, s.start_bar) for p, s in cand.pedal_after_spun(figs)] == [(3, 1), (7, 6)]


def check_the_holder_class_matches_draw_companion_on_the_span_locus() -> None:
    """The pedal span is the second span (phrase_index 1), segment 0, at bar 55: stream index
    131*1 + 71*55 + 71 (the companion salt) + 0 = 4107, spread slot 7 -- the first `drone` slot of 7/93."""
    locus = Locus(phrase_index=1, segment=0, span_start_bar=55, base_subdivision=SUBDIVISION, is_minor=False)
    expected = draw_companion(locus=locus, ordinal=0)
    assert expected == "drone", "the fixture must sit on the minority class, so a wrong Locus cannot pass"
    assert _holders([_spun(1, 54), _pedal(55, 2)]) == [
        {"kind": cand.KIND_B, "pedal_start": 55, "prev_spun_start": 1, "holder_class": expected, "pinned": False}]


def check_a_pinned_companion_overrides_the_draw() -> None:
    rows = _holders([_spun(1, 2), _pedal(3, 1, companion="root_kick")])
    assert [(r["holder_class"], r["pinned"]) for r in rows] == [("root_kick", True)]


def check_a_pedal_span_with_no_span_recipe_is_refused_naming_it() -> None:
    figs = [_spun(1, 2), _pedal(3, 1)]
    with pytest.raises(AssertionError, match="pedal span at bar 3 .* has no SpanRecipe"):
        _holders(figs, resolved_from=figs[:1])


def check_a_cell_less_span_the_vm_delegates_to_the_spun_engine_is_refused() -> None:
    cell_less = dataclasses.replace(_spun(3, 1), spun_cell=None)
    with pytest.raises(AssertionError, match="span at bar 3 carries no spun cell"):
        _holders([_spun(1, 2), cell_less])


# --- measure: the plan read, the route, the stamps ----------------------------------------------------------------

def check_a_refused_plan_has_no_candidates() -> None:
    assert cand.measure(_read([_spun(1, 2), _spun(3, 2)], stage="register")) == []


def check_measure_stamps_kind_genre_and_seed_in_the_artefact_order() -> None:
    """No pedal span, so no VM route is asked for, even on a Form that has none."""
    rows = cand.measure(_read([_spun(1, 2), _spun(3, 2, key="G")]))
    assert [list(r) for r in rows] == [["kind", "genre", "seed", "bar", "prev_span_start", "fig_voice", "cause",
                                        "suspension_span", "from_key_prev", "from_key"]]
    assert (rows[0]["kind"], rows[0]["genre"], rows[0]["seed"], rows[0]["bar"]) == (cand.KIND_A, "fixture", 7, 3)


def check_a_pedal_on_a_form_with_no_vm_route_is_refused() -> None:
    with pytest.raises(AssertionError, match="ImitativeModel plan .* no VM route"):
        cand.measure(_read([_spun(1, 2), _pedal(3, 1)]))


def check_a_device_schedule_plan_off_the_vm_is_refused() -> None:
    """The route is production's own `resolved_plan`, which refuses a brief off the VM itself (S1.0 C1)."""
    with pytest.raises(AssertionError, match="composes only under `realizer: vm` .*'legacy'"):
        cand.measure(_read([_spun(1, 2), _pedal(3, 1)], model="device_schedule"))


# --- summarise ----------------------------------------------------------------------------------------------------

def check_summarise_counts_the_two_lists() -> None:
    """The lists themselves are the artefact's rows (the CLI writes {summary, rows}), so only counts are here."""
    a = cand.measure(_read([_spun(1, 2), _spun(3, 1, family=SEQUENCE_APPLIED_FAMILY), _spun(4, 1, key="G")]))
    b = [{"kind": cand.KIND_B, "genre": "fixture", "seed": 7, **{k: v for k, v in r.items() if k != "kind"}}
         for r in _holders([_spun(1, 54), _pedal(55, 2)])]
    assert [r["bar"] for r in a] == [3, 4] and all(r["kind"] == cand.KIND_A for r in a)
    got = cand.summarise(a + b)
    assert list(got) == ["counts"]
    assert got["counts"] == {
        "rows_per_genre": {cand.KIND_A: {"fixture": 2}, cand.KIND_B: {"fixture": 1}},
        "plans_per_genre": {cand.KIND_A: {"fixture": 1}, cand.KIND_B: {"fixture": 1}},
        "s1_5a_causes": {"family": 2, "key_seam": 1}, "s1_5a_suspension_spans": {"fixture": 1},
        "s1_5b_holder_classes": {"drone": 1}, "s1_5b_pinned": 0}


def check_a_row_of_unknown_kind_is_refused() -> None:
    with pytest.raises(AssertionError, match="unknown kind"):
        cand.summarise([{"kind": "s1_5c", "genre": "fixture", "seed": 1}])


def check_the_item_names_its_artefact() -> None:
    assert [(i.artefact, i.measure, i.summarise) for i in cand.ITEMS] == [
        ("s1_5_candidates.yaml", cand.measure, cand.summarise)]
