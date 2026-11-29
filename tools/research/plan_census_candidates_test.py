"""tools/research/plan_census_candidates: census item (vii), the S1.5a and S1.5b candidate lists.

No compose: figuration spans and the scoring are hand-built (dto_builders), and their textures planned by
production's own `plan_texture`. The holder class is checked against `draw_companion` on a Locus written out by
hand, at a span start whose stream index falls on the spread's first drone slot, so a wrong Locus cannot pass.
Falsifiers (E007): a pedal span with no planned holder (in `holder_rows` and through `measure`), overlapping
spans, a row of unknown kind, a seam on a family neither spun nor pedal (`seam_class`), and a scoring carrying no
formation (`tenure_starts`) are each REFUSED.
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
from common.constants import FIGURE_FAMILY_PEDAL, SPUN_FIGURE_FAMILIES  # noqa: E402
from common.domain import FigurationSpec, GestureCell  # noqa: E402
from common.domain_owner_schedule import of_bars  # noqa: E402
from common.formation_load import load_formation  # noqa: E402
from common.testing.dto_builders import a_brief, a_figuration_spec, a_plan, a_scoring, a_seat_targets  # noqa: E402
from composition_model import get_model  # noqa: E402
from composition_model.device_schedule_texture import SEQUENCE_APPLIED_FAMILY, SEQUENCE_DEFAULT_FAMILY  # noqa: E402
from realizer.realize_companion_draw import draw_companion  # noqa: E402
from realizer.realize_context import Locus  # noqa: E402
from planner.texture_plan import plan_texture  # noqa: E402

S, B = "soprano", "bass"
_PART_OF_ROLE: dict[str, int] = {S: 0, B: 1}   # the lead / owner part each role word is on keyboard_2 (K2, K3)
_E = Fraction(1, 8)
CELL = GestureCell(intervals=(1, 1), durations=(_E, _E, _E))
OTHER_CELL = GestureCell(intervals=(-1, 2), durations=(_E, _E, _E))
SUBDIVISION = 4
_SPIN = "spin"
# The scoring every candidate read and every planned texture runs on: keyboard_2, formed (the carrier of a span naming
# no lead part is the formation's first part, so a formation-less scoring is refused).
_SCORING = dataclasses.replace(a_scoring(), formation=load_formation("keyboard_2"))


def _spun(start: int, bars: int, *, role: str = S, key: str = "C", cell: GestureCell = CELL,
          family: str = SEQUENCE_DEFAULT_FAMILY, develop: str | None = None) -> FigurationSpec:
    return dataclasses.replace(a_figuration_spec(start_bar=start, bars=bars, from_key=key,
                                                 lead_part=_PART_OF_ROLE[role]),
                               spun_cell=cell, figure_family=family, spun_develop=develop)


def _pedal(start: int, bars: int) -> FigurationSpec:
    """A pedal span, its arpeggio led by the first part (the foundation holds the pedal)."""
    return dataclasses.replace(a_figuration_spec(start_bar=start, bars=bars, lead_part=_PART_OF_ROLE[S]),
                               figure_family=FIGURE_FAMILY_PEDAL)


def _planned(figs: list[FigurationSpec]) -> list[FigurationSpec]:
    """*figs* with their textures planned by production's `plan_texture`, every bar owned by its span's lead
    PART (K3: the span's lead IS its bars' owner; part 0 the soprano, part 1 the bass on keyboard_2)."""
    leads = [f.lead_part for f in sorted(figs, key=lambda f: f.start_bar) for _b in range(f.bars)]
    owners = of_bars(first_bar=min(f.start_bar for f in figs), owners=leads, causes=[_SPIN] * len(leads))
    return plan_texture(figurations=figs, owners=owners, scoring=_SCORING, base_subdivision=SUBDIVISION,
                        seat_targets=a_seat_targets())


def _holders(figs: list[FigurationSpec]) -> list[dict]:
    return cand.holder_rows(pairs=cand.pedal_after_spun(_planned(figs)))


def _read(figs: list[FigurationSpec], *, model: str = "imitative", stage: str = DONE) -> PlanRead:
    return PlanRead(genre="fixture", seed=7, home_key=None, stage_reached=stage, refusal=None, brief=a_brief(),
                    scoring=_SCORING, model=get_model(model), pair=None, plan=a_plan(figurations=figs), trace=())


# --- S1.5a: starts inside a tenure --------------------------------------------------------------------------------

def check_a_start_inside_a_tenure_is_listed_and_a_start_at_a_swap_is_not() -> None:
    figs = [_spun(1, 2), _spun(3, 2, key="G"), _spun(5, 2, role=B, key="G"),
            _spun(7, 1, role=B, key="G", family=SEQUENCE_APPLIED_FAMILY)]
    rows = cand.tenure_starts(figurations=figs, scoring=_SCORING)
    assert [(r["bar"], r["prev_span_start"], r["fig_voice"], r["cause"], r["suspension_span"]) for r in rows] == [
        (3, 1, 0, ["key_seam"], False), (7, 5, 1, ["family"], True)], "bar 5 is the swap: not inside a tenure"
    assert (rows[0]["from_key_prev"], rows[0]["from_key"]) == ("C", "G")


def check_the_cause_names_every_change_and_otherwise_the_block_seam() -> None:
    figs = [_spun(1, 2), _spun(3, 1, develop="descend", cell=OTHER_CELL), _spun(4, 1, develop="descend",
                                                                             cell=OTHER_CELL)]
    rows = cand.tenure_starts(figurations=figs, scoring=_SCORING)
    assert [(r["bar"], r["cause"]) for r in rows] == [(3, ["develop", "cell"]), (4, [cand.BLOCK_SEAM])]


def check_a_spun_start_after_a_gap_or_a_pedal_is_outside_a_tenure() -> None:
    figs = [_spun(1, 2), _pedal(3, 1), _spun(4, 2), _spun(8, 1)]   # bars 6-7: a cadence, no span
    assert cand.tenure_starts(figurations=figs, scoring=_SCORING) == []


def check_a_span_naming_no_lead_part_rides_the_first_part() -> None:
    """The carrier is the span's lead part, or the formation's FIRST part where it names none (a Form with no owner
    schedule): an unowned span after a soprano-led one keeps the tenure, after a bass-led one it is a swap.
    Falsifiable against a carrier that read a missing lead part as the bass, or as no carrier at all."""
    unowned = dataclasses.replace(_spun(3, 2), lead_part=None)
    kept = cand.tenure_starts(figurations=[_spun(1, 2), unowned], scoring=_SCORING)
    assert [(r["bar"], r["fig_voice"]) for r in kept] == [(3, 0)]
    assert cand.tenure_starts(figurations=[_spun(1, 2, role=B), unowned], scoring=_SCORING) == []


def check_a_scoring_with_no_formation_is_refused() -> None:
    """Must-reject (K12a, nvoice_parts.md S10.6 item 155): a span naming no lead part rides the formation's first
    part, so a hand-built scoring carrying no formation is refused by name, never read off a rank order."""
    with pytest.raises(AssertionError, match="carries none"):
        cand.tenure_starts(figurations=[_spun(1, 2), dataclasses.replace(_spun(3, 2), lead_part=None)],
                           scoring=a_scoring())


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
        {"kind": cand.KIND_B, "pedal_start": 55, "prev_spun_start": 1, "holder_class": expected}]


def check_a_pedal_span_with_no_planned_holder_is_refused_naming_it() -> None:
    with pytest.raises(AssertionError, match="pedal span at bar 3 .* carries no planned holder per bar"):
        cand.holder_rows(pairs=cand.pedal_after_spun([_spun(1, 2), _pedal(3, 1)]))


def check_a_cell_less_span_of_another_family_is_refused() -> None:
    """A span with no spun cell after a spun one, whose family plans no holder, is not a pedal span."""
    cell_less = dataclasses.replace(_spun(3, 1), spun_cell=None)
    with pytest.raises(AssertionError, match="span at bar 3 .* carries no planned holder per bar"):
        _holders([_spun(1, 2), cell_less])


# --- S1.5b: the seam classes --------------------------------------------------------------------------------------

@pytest.mark.parametrize("family", sorted(SPUN_FIGURE_FAMILIES))
def check_the_seam_class_reads_each_side_as_spun_or_pedal(family: str) -> None:
    spun, pedal = _spun(1, 2, family=family), _pedal(3, 2)
    pairs = ((spun, spun), (spun, pedal), (pedal, pedal), (pedal, spun))
    assert [cand.seam_class(prev=a, spec=b) for a, b in pairs] == [
        cand.SPUN_SPUN, cand.SPUN_PEDAL, cand.PEDAL_PEDAL, cand.PEDAL_SPUN]
    assert cand.PEDAL_ENTRY == (cand.SPUN_PEDAL, cand.PEDAL_PEDAL)


@pytest.mark.parametrize("family", [None, "broken_chord"])
def check_a_seam_on_a_family_neither_spun_nor_pedal_is_refused(family: str | None) -> None:
    """Must-reject: a span that is neither a pedal span nor a spun one (no family -- the brief's whole-piece one --
    or a family the VM does not claim) has no seam class, on either side of the seam."""
    other = dataclasses.replace(_spun(3, 1), figure_family=family)
    with pytest.raises(AssertionError, match="the seam into bar 3 joins families"):
        cand.seam_class(prev=_spun(1, 2), spec=other)
    with pytest.raises(AssertionError, match="the seam into bar 4 joins families"):
        cand.seam_class(prev=other, spec=_pedal(4, 1))


# --- measure: the plan read, the route, the stamps ----------------------------------------------------------------

def check_a_refused_plan_has_no_candidates() -> None:
    assert cand.measure(_read([_spun(1, 2), _spun(3, 2)], stage="register")) == []


def check_measure_stamps_kind_genre_and_seed_in_the_artefact_order() -> None:
    rows = cand.measure(_read([_spun(1, 2), _spun(3, 2, key="G")]))
    assert [list(r) for r in rows] == [["kind", "genre", "seed", "bar", "prev_span_start", "fig_voice", "cause",
                                        "suspension_span", "from_key_prev", "from_key"]]
    assert (rows[0]["kind"], rows[0]["genre"], rows[0]["seed"], rows[0]["bar"]) == (cand.KIND_A, "fixture", 7, 3)


def check_measure_lists_a_planned_pedal_holder() -> None:
    rows = cand.measure(_read(_planned([_spun(1, 54), _pedal(55, 2)])))
    assert [(r["kind"], r["pedal_start"], r["holder_class"]) for r in rows if r["kind"] == cand.KIND_B] == [
        (cand.KIND_B, 55, "drone")]


def check_measure_refuses_a_pedal_whose_texture_was_never_planned() -> None:
    with pytest.raises(AssertionError, match="pedal span at bar 3 .* carries no planned holder per bar"):
        cand.measure(_read([_spun(1, 2), _pedal(3, 1)]))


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
        "s1_5b_holder_classes": {"drone": 1}}


def check_a_row_of_unknown_kind_is_refused() -> None:
    with pytest.raises(AssertionError, match="unknown kind"):
        cand.summarise([{"kind": "s1_5c", "genre": "fixture", "seed": 1}])


def check_the_item_names_its_artefact() -> None:
    assert [(i.artefact, i.measure, i.summarise) for i in cand.ITEMS] == [
        ("s1_5_candidates.yaml", cand.measure, cand.summarise)]
