"""tools/research/plan_census_seats: census item (i), seat clearance incidence per sounding spun chord window (a T span, a
D.solo's, yields no row since S1.4 B3: its walk is tacet, with no window to seat).

No compose: every plan is hand-built (dto_builders) and read through the plan's own seat: the runner's planned root
off fill 1's line-plan door (`register.support_seat.planned_runner_root`; every fixture span carries the door at its
trajectory seat, `tests.runner_door_fixture`, docs/Tier3_Design/figure_memory.md S3.4) and the support fill 2 seats
(`register.support_seat.planned_support_seat`). The harpsichord default of `a_scoring` seats a C chord's support at
36/48/60 (LH 29-65) or 60/72/84 (RH 53-89); the (1, 1) cell's figure seat window admits C roots 60/72 in the RH and
36/48 in the LH. One fixture per class
(`reoctave` and `relaxed` at `classify`: since S1.3 the render seats on the lane and refuses one that does not clear,
so a measured window is `kept` or refused), the bass-led at-or-below pick, a split bar, and the sentinel's
equivalence to a hand-computed pick. Falsifiers (E007): a stamped walk seat of 0 on a spun bar, a spun span with no
lane door (the legacy row the census wrote before S1.1a deleted the plan-less seat), and a lane inside the figure's
octave, off the root seats or in a compass with no clearing seat (the re-octave and relaxation S1.3 deleted) each
surface HEAD's assert; a window-0 figure root that disagrees with the plan is a mismatch, never a class; each
self-check reports the row that breaks it.
"""
from __future__ import annotations

import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan_census_seats as pcs  # noqa: E402
from nvoice_plan_read import DONE, PlanRead  # noqa: E402
from common.domain import GestureCell, Scoring  # noqa: E402
from common.formation_load import load_formation  # noqa: E402
from common.testing.dto_builders import (  # noqa: E402
    a_brief, a_figuration_spec, a_grid, a_instrument, a_plan, a_scoring, a_slot, a_textured, a_variant)
from composition_model.device_schedule_model import DeviceScheduleModel  # noqa: E402
from register.skeleton import octave_seats  # noqa: E402
from register.span_frame import texture_of  # noqa: E402
from common.domain_lane import WindowLane  # noqa: E402
from tests.runner_door_fixture import with_runner_door  # noqa: E402

CELL = GestureCell(intervals=(1, 1), durations=(Fraction(1, 4),) * 3)
RH_C_SEATS = octave_seats(1, "C", 0, 53, 89)   # C roots 60, 72, 84
LH_C_SEATS = octave_seats(1, "C", 0, 29, 65)   # C roots 36, 48, 60
# The fixture scorings carry the two-part keyboard's formation, as a composed plan's does: the rows name a span's
# lead part by its word (part 0 the soprano, part 1 the bass).
FORMATION = load_formation("keyboard_2")
NARROW = {0: a_instrument(name="rh", sounding_low=53, sounding_high=89),
          1: a_instrument(name="lh", sounding_low=55, sounding_high=65)}   # the LH seats C at 60 alone


def _spec(*, register_targets: tuple[int, ...], walk_seats: tuple[int, ...] = (), lead_part: int = 0,
          solo: bool = False, later: dict[tuple[int, int], int] | None = None, grid=None):
    """A one-bar held-support span with its planned texture, its principal seated T on a D.solo span, and fill 1's
    door planning its runner at the trajectory seat over *grid*'s windows (the default grid's); the walk seats are
    stamped as first-window lanes of its walk voice (a 0 seat leaves the bar unlaned), and *later* as a split bar's
    derived later-window lanes, (bar, w) -> seat, as `register_lanes` stamps them."""
    spec = a_textured(spec=replace(a_figuration_spec(start_bar=1, bars=1, lead_part=lead_part,
                                                     gait_variant=a_variant(register_targets=register_targets)),
                                   spun_cell=CELL, figure_family="spun_gesture"), scoring=a_scoring(), tacet=solo)
    lanes = {texture_of(spec=spec).principal: {**{(bar, 0): WindowLane(target=t, lo=0, hi=127, derived=False)
                                                  for bar, t in enumerate(walk_seats, start=1) if t},
                                               **{key: WindowLane(target=t, lo=0, hi=127, derived=True)
                                                  for key, t in (later or {}).items()}}} if walk_seats else None
    (doored,) = with_runner_door(figurations=[spec], grid=grid if grid is not None else a_grid(),
                                 bar_length=Fraction(1), scoring=a_scoring())
    return replace(doored, gait_variant=replace(doored.gait_variant, lanes=lanes))


def _scored(scoring: Scoring) -> Scoring:
    """*scoring* carrying the fixture formation."""
    return replace(scoring, formation=FORMATION)


def _read(spec, *, genre: str = "prelude", seed: int = 1, grid=None, scoring=None, model=None,
          stage: str = DONE) -> PlanRead:
    plan = a_plan(genre=genre, total_bars=1, figurations=[spec], harmonic_grid=grid if grid is not None else a_grid())
    return PlanRead(genre=genre, seed=seed, home_key=None, stage_reached=stage, refusal=None, brief=a_brief(),
                    scoring=_scored(scoring if scoring is not None else a_scoring()), model=model, pair=None,
                    plan=plan,
                    trace=())


def _one(read: PlanRead) -> dict[str, object]:
    rows = pcs.measure(read)
    assert len(rows) == 1, rows
    return rows[0]


def _pick(row: dict[str, object]) -> tuple[object, ...]:
    return tuple(row[k] for k in ("fig_root", "target", "unfiltered_seat", "head_seat", "any_clear", "class"))


# --- one fixture per class ---------------------------------------------------------------------------------------

def check_a_walk_seat_clearing_the_figure_is_kept() -> None:
    row = _one(_read(_spec(register_targets=(72,), walk_seats=(48,))))
    assert _pick(row) == (72, 48, 48, 48, True, pcs.KEPT)
    assert (row["seat_source"], row["fig_root_matches_plan"], row["gap_head"]) == (pcs.WALK_DP, True, 24)
    assert "solo" not in row, "a row is a sounding window: the per-row solo flag went with S1.4 B3"
    assert pcs.negative_results([row]) == []


def check_a_walk_seat_inside_the_figures_octave_is_the_reoctave_class() -> None:
    """The aim 60 sits on the figure's own root and 48 clears: the class HEAD re-octaved until S1.3."""
    assert pcs.classify(seats=LH_C_SEATS, target=60, fig_root=60, fig_is_upper=True, bar=1) == (60, True, pcs.REOCTAVE)


def check_a_narrow_support_compass_is_the_relaxed_class() -> None:
    """A support compass of [55, 65] seats C only at 60, the figure's own root: nothing clears."""
    seats = octave_seats(1, "C", 0, 55, 65)
    assert pcs.classify(seats=seats, target=60, fig_root=60, fig_is_upper=True, bar=1) == (60, False, pcs.RELAXED)


@pytest.mark.parametrize("walk_seat, scoring, match", [
    (60, None, "the plan's lane 60 is not the support seat the seat rule picks"),
    (50, None, "the plan's lane 50 is not the support seat the seat rule picks"),
    (60, NARROW, r"no support seat \[60\] clears the figure's root 60 by 8"),
], ids=["in the figure's octave", "off the root seats", "no clearing seat"])
def check_a_lane_heads_render_cannot_seat_on_surfaces_its_assert(walk_seat: int, scoring: dict | None,
                                                                 match: str) -> None:
    """Must-reject (S1.3): the render seats on the lane, so the re-octave, the relaxation and a DP seat off the render
    set -- classes this census counted on HEAD before S1.3 -- now surface the render's refusal, uncaught."""
    with pytest.raises(AssertionError, match=match):
        pcs.measure(_read(_spec(register_targets=(60,) if walk_seat == 60 else (72,), walk_seats=(walk_seat,)),
                          scoring=None if scoring is None else a_scoring(assignments=scoring)))


def check_a_bass_led_support_is_seated_on_its_walk_seat() -> None:
    """Bass-led: the support (the RH) seats on its lane, 72 -- the row the legacy regime wrote for prelude_arch
    before S1.1a (64 + the 12 lift), now read off the lane like every other."""
    row = _one(_read(_spec(register_targets=(48,), walk_seats=(72,), lead_part=1)))
    assert _pick(row) == (48, 72, 72, 72, True, pcs.KEPT)
    assert (row["seat_source"], row["lead_role"]) == (pcs.WALK_DP, "bass")


@pytest.mark.parametrize("lead_part", [0, 1], ids=["soprano", "bass"])
def check_a_spun_span_with_no_lane_door_surfaces_heads_assert(lead_part: int) -> None:
    """Must-reject (S1.1a): the legacy row is gone -- a spun span with no lane door is refused by HEAD's own seat,
    uncaught, never classed as `legacy`. Falsifiable: the deleted plan-less branch returned a legacy row here."""
    with pytest.raises(AssertionError, match=r"no lane door \(lanes None\)"):
        pcs.measure(_read(_spec(register_targets=(72,) if lead_part == 0 else (48,), lead_part=lead_part)))


def check_a_split_bar_gives_one_row_per_window() -> None:
    """C then G at the half: window 1 re-seats the figure onto G (67, nearest the bar's 72) and the support onto
    G nearest the bar's walk seat 48 (43) -- the seat the plan derives for that window and stamps as its lane
    (S1.0 C12/C14), on which the render's pick is idempotent; the row's target stays the bar's walk seat, the S0
    comparator. Only window 0 is compared with the planned root."""
    grid = a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(1, 2)),
                         a_slot(start=Fraction(1, 2), end=Fraction(1), function="D", numeral="V", root_pc=7,
                                chord_pcs=frozenset({7, 11, 2}))))
    rows = pcs.measure(_read(_spec(register_targets=(72,), walk_seats=(48,), later={(1, 1): 43}, grid=grid),
                             grid=grid))
    assert [(r["window"], r["n_windows"]) for r in rows] == [(0, 2), (1, 2)]
    assert _pick(rows[1]) == (67, 48, 43, 43, True, pcs.KEPT)
    assert [r["fig_root_matches_plan"] for r in rows] == [True, None]
    assert pcs.negative_results(rows) == [], "the DP check reads window 0 only"


def check_the_sentinel_reduces_to_heads_own_pick() -> None:
    """Hand-computed: soprano-led takes the nearest seat (a tie keeps the lower octave); bass-led takes the
    nearest AT OR BELOW the target, and the nearest outright only when nothing lies at or below."""
    soprano = {65: 60, 66: 60, 70: 72, 90: 84, 50: 60}
    bass = {65: 60, 71: 60, 72: 72, 50: 60, 90: 84}
    for target, want in soprano.items():
        assert pcs.classify(seats=RH_C_SEATS, target=target, fig_root=100, fig_is_upper=True, bar=1)[0] == want
    for target, want in bass.items():
        assert pcs.classify(seats=RH_C_SEATS, target=target, fig_root=30, fig_is_upper=False, bar=1)[0] == want


def check_the_bass_led_pick_is_not_the_nearest() -> None:
    """Target 80: the nearest seat is 84, but a bass-led support sits at or below its target, on 72."""
    assert pcs.classify(seats=RH_C_SEATS, target=80, fig_root=48, fig_is_upper=False, bar=1) == (72, True, pcs.KEPT)


# --- must reject ------------------------------------------------------------------------------------------------

def check_a_stamped_walk_seat_of_zero_surfaces_heads_assert() -> None:
    with pytest.raises(AssertionError, match="no lane \\(no walk seat\\)"):
        pcs.measure(_read(_spec(register_targets=(72,), walk_seats=(0,))))


def check_a_window0_figure_root_off_the_plan_is_a_mismatch_not_a_class() -> None:
    """The plan names 61, which is no C root: the seat takes 60, so S1.3's premise fails in this window."""
    row = _one(_read(_spec(register_targets=(61,), walk_seats=(48,))))
    assert (row["fig_root"], row["planned_fig_root"], row["fig_root_matches_plan"], row["class"]) == (
        60, 61, False, pcs.MISMATCH)
    summary = pcs.summarise([row])
    assert [n["check"] for n in summary["negative_results"]] == ["fig_root_matches_plan"]
    assert summary["pooled_dp"]["mismatch"] == 1 and summary["pooled_dp"][pcs.KEPT] == 0


def check_a_dp_seat_outside_the_render_set_is_reported() -> None:
    """A walk seat of 50 is no C root, so the unfiltered pick lands on 48: the DP seat is not a render seat. The
    render refuses such a lane since S1.3, so the row is the measured kept row with its target moved."""
    row = {**_one(_read(_spec(register_targets=(72,), walk_seats=(48,)))), "target": 50}
    assert [(n["check"], n["bar"], n["window"]) for n in pcs.negative_results([row])] == [
        ("dp_seat_in_render_set", 1, 0)]


def check_a_kept_row_off_the_head_seat_is_reported() -> None:
    row = {**_one(_read(_spec(register_targets=(72,), walk_seats=(48,)))), "head_seat": 36}
    assert [n["check"] for n in pcs.negative_results([row])] == ["kept_is_head_seat"]


def check_a_relaxed_row_short_of_the_widest_gap_is_reported() -> None:
    """The render refuses a window with no clearing seat since S1.3, so the row is a measured one re-classed."""
    row = {**_one(_read(_spec(register_targets=(72,), walk_seats=(48,)))), "class": pcs.RELAXED, "gap_head": -12,
           "gap_widest": 0}
    assert [n["check"] for n in pcs.negative_results([row])] == ["relaxed_is_widest_gap"]


def check_an_empty_seat_set_is_refused() -> None:
    with pytest.raises(AssertionError, match="empty support seat set"):
        pcs.classify(seats=(), target=60, fig_root=72, fig_is_upper=True, bar=3)


# --- applicability and the summary -------------------------------------------------------------------------------

def check_a_refused_plan_or_a_plan_without_spun_spans_has_no_rows() -> None:
    spec = _spec(register_targets=(72,), walk_seats=(48,))
    assert pcs.measure(_read(spec, stage="plan")) == []
    assert pcs.measure(_read(replace(spec, spun_cell=None))) == []


def check_a_t_span_yields_no_rows() -> None:
    """Where the span's texture seats its principal T (S1.0 C7; `SpanTexture.runner_alone`) the render renders the
    runner alone (S1.4 B1) and the plan scripts the walk no window and stamps it no lane (B3): the span is skipped
    before the seat is read, lane or none, on any Form -- a lane-less T span would otherwise surface the seat's
    refusal."""
    assert pcs.measure(_read(_spec(register_targets=(72,), solo=True))) == []
    assert pcs.measure(_read(_spec(register_targets=(72,), walk_seats=(48,), solo=True))) == []
    assert len(pcs.measure(_read(_spec(register_targets=(72,), walk_seats=(48,))))) == 1


def check_a_span_with_no_planned_texture_is_refused() -> None:
    spec = replace(_spec(register_targets=(72,), walk_seats=(48,)), texture=None)
    with pytest.raises(AssertionError, match="carries no planned texture"):
        pcs.measure(_read(spec))


def check_the_summary_pools_by_seat_regime() -> None:
    """Every spun window is DP-seated since S1.1a, so the arch genre's pools with the rest (no genre is named in
    the tool) and the legacy reference row is empty -- its shape kept, the staged census's. The re-octave row is a
    measured row re-classed: the render refuses a lane that does not clear since S1.3. No pool carries a D.solo
    block since S1.4 B3 (a tacet walk has no window)."""
    kept = pcs.measure(_read(_spec(register_targets=(72,), walk_seats=(48,)), seed=1))
    reoct = [{**row, "class": pcs.REOCTAVE, "head_seat": 36} for row in pcs.measure(_read(
        _spec(register_targets=(72,), walk_seats=(48,)), seed=2, model=DeviceScheduleModel()))]
    toccata = pcs.measure(_read(_spec(register_targets=(72,), walk_seats=(48,)), genre="praeludium"))
    arch = pcs.measure(_read(_spec(register_targets=(48,), walk_seats=(72,), lead_part=1), genre="prelude_arch",
                             seed=1000))
    summary = pcs.summarise(kept + reoct + toccata + arch)
    assert summary["by_genre_seed"]["prelude"] == {
        1: {"windows": 1, "kept": 1, "reoctave": 0, "relaxed": 0, "mismatch": 0, "reoctave_share": 0.0},
        2: {"windows": 1, "kept": 0, "reoctave": 1, "relaxed": 0, "mismatch": 0, "reoctave_share": 1.0}}
    dp = summary["pooled_dp"]
    assert (dp["genres"], dp["windows"], dp["reoctave"], dp["reoctave_share"]) == (
        ["praeludium", "prelude", "prelude_arch"], 4, 1, 0.25), "a share is written to SHARE_PLACES (3)"
    assert "solo" not in dp and "solo" not in summary["reference_legacy"], "no pool counts a tacet walk"
    ref = summary["reference_legacy"]
    assert (ref["genres"], ref["windows"], ref["reoctave_share"]) == ([], 0, None)
    assert summary["self_checks"]["kept_is_head_seat"] == {"applied": 3, "failed": 0}, "the three kept windows"
    assert summary["self_checks"]["dp_seat_in_render_set"] == {"applied": 4, "failed": 0}, "every window 0, laned"
    assert summary["definitions"] == pcs.DEFINITIONS and summary["negative_results"] == []


def check_an_empty_pool_has_no_share() -> None:
    assert pcs.summarise([])["pooled_dp"]["reoctave_share"] is None


def check_the_referent_count_names_relaxed_and_missing_seeds() -> None:
    summary = {"by_genre_seed": {"prelude": {1: {"relaxed": 0}, 2: {"relaxed": 3}, 4: {"relaxed": 1}}}}
    got = pcs.referent_relaxations(summary, genre="prelude", seeds=[1, 2, 3, 4])
    assert (got["relaxed"], got["relaxed_seeds"], got["missing"]) == (4, [2, 4], [3])
    assert pcs.referent_relaxations(summary, genre="praeludium", seeds=[1])["missing"] == [1]


def check_the_item_names_its_artefact() -> None:
    (item,) = pcs.ITEMS
    assert (item.artefact, item.measure, item.summarise) == ("seat_clearance.yaml", pcs.measure, pcs.summarise)
