"""tools/nvoice_s1_1a_{plan,render,reporter}: S1.1a's dark reporter -- its refusals, its per-bar classification,
its note arithmetic, its counts, and one real seed end to end.

Hand-built inputs throughout, except the smoke test: ONE seed of the arch genre, planned twice and composed twice in
process (a few seconds). No genre is named (M010): the arch genre is the census population's genre whose Form is
`PreludeArchModel`'s, and its slice is the one its occasion's genres declare -- the slice S1.1a overlays. The smoke
test asserts the reporter's SHAPE (every body bar once, seats on the spun bars only, the plan the render played),
never a measured number: those are the build plan's hard-stop readings, read off a run, not pinned here (E008).
Falsifiers (E007): a legacy brief that already declares a slice, an overlay brief without it, a legacy plan that did
not build, an overlay plan that moved beyond its lanes, a malformed entry violation, a composed plan that is not the
plan layer's, and a note before bar 1 are each REFUSED.
"""
from __future__ import annotations

import dataclasses
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_s1_1a_plan as plan_layer  # noqa: E402
import nvoice_s1_1a_render as render_layer  # noqa: E402
import nvoice_s1_1a_reporter as reporter  # noqa: E402
import plan_census_arch as arch  # noqa: E402
from nvoice_plan_read import DONE, PlanRead  # noqa: E402
from common.domain import Note  # noqa: E402
from common.domain_lane import WindowLane  # noqa: E402
from common.testing.dto_builders import a_brief, a_figuration_spec, a_grid, a_note, a_plan, a_slot, a_variant  # noqa: E402
from composition_model.prelude_arch import PreludeArchModel  # noqa: E402
from driver_scoring import GENRES_DIR  # noqa: E402

GENRE = "fixture_genre"
SLICE = "fixture_slice"


def _read(*, register_slice: str = "", stage: str = DONE, brief: bool = True) -> PlanRead:
    return PlanRead(genre=GENRE, seed=1, home_key=None, stage_reached=stage, refusal=None,
                    brief=dataclasses.replace(a_brief(), register_slice=register_slice) if brief else None,
                    scoring=None, model=None, pair=None, plan=None, trace=())


# -- the plan layer's refusals --------------------------------------------------------------------------------------

def check_the_preconditions_pass_a_legacy_plan_and_its_overlay() -> None:
    plan_layer.preconditions(legacy=_read(), overlay=_read(register_slice=SLICE), slice_name=SLICE)


def check_a_legacy_brief_that_already_declares_a_slice_is_refused() -> None:
    with pytest.raises(AssertionError, match="S1.1a has landed"):
        plan_layer.preconditions(legacy=_read(register_slice=SLICE), overlay=_read(register_slice=SLICE),
                                 slice_name=SLICE)


def check_an_overlay_brief_without_the_slice_is_refused() -> None:
    with pytest.raises(AssertionError, match="never reached the brief"):
        plan_layer.preconditions(legacy=_read(), overlay=_read(register_slice="other"), slice_name=SLICE)


@pytest.mark.parametrize(("legacy", "overlay"), [(_read(stage="plan"), _read(register_slice=SLICE)),
                                                 (_read(), _read(brief=False, stage="resolve"))])
def check_a_legacy_plan_that_did_not_build_or_an_unresolved_overlay_is_refused(legacy: PlanRead,
                                                                                overlay: PlanRead) -> None:
    with pytest.raises(AssertionError, match="HEAD composes every legacy seed"):
        plan_layer.preconditions(legacy=legacy, overlay=overlay, slice_name=SLICE)


def check_an_overlay_plan_is_the_legacy_plan_plus_its_lanes() -> None:
    """Lanes alone are the register plan's; anything else moved means two pieces, refused."""
    spec = dataclasses.replace(a_figuration_spec(), gait_variant=a_variant())
    laned = dataclasses.replace(spec, gait_variant=dataclasses.replace(
        a_variant(), lanes={0: {(1, 0): WindowLane(target=60, lo=57, hi=63, derived=False)}}))
    legacy = a_plan(figurations=[spec])
    plan_layer.assert_one_plan(legacy=legacy, overlay=a_plan(figurations=[laned]))
    with pytest.raises(AssertionError, match="beyond the lanes"):
        plan_layer.assert_one_plan(legacy=legacy, overlay=a_plan(figurations=[dataclasses.replace(laned, bars=3)]))
    with pytest.raises(AssertionError, match="beyond the lanes"):
        plan_layer.assert_one_plan(legacy=legacy, overlay=a_plan(
            figurations=[laned], harmonic_grid=a_grid(slots=(a_slot(root_pc=7),))))


# -- the entry violations and the move class -------------------------------------------------------------------------

def check_an_entry_violation_reads_as_kind_voice_bar_and_phase() -> None:
    phases = {5: "SPIN", 29: "GATHER"}
    assert plan_layer.entry_row("reentry v1 bar 29: window after tacet with no entry event", phases) == {
        "kind": "reentry", "voice": 1, "bar": 29, "phase": "GATHER"}
    assert plan_layer.entry_row("clearance v0/1 bar 5: 6 < 8", phases) == {
        "kind": "clearance", "voice": 0, "bar": 5, "phase": "SPIN"}


@pytest.mark.parametrize("text", ["reentry bar 29: no voice", "reentry v1 bar x: no bar", "reentry v1 bar 29"])
def check_a_malformed_entry_violation_is_refused(text: str) -> None:
    with pytest.raises(AssertionError, match="does not read as"):
        plan_layer.entry_row(text, {29: "GATHER"})


@pytest.mark.parametrize(("seats", "expected"), [
    # legacy, nearest home, dp raw, dp seat, new seat
    ((65, 77, 77, 77, 65), None),                          # unmoved: no class, whatever the DP says
    ((65, 77, 77, 77, 77), plan_layer.OCTAVE_TO_HOME),     # the DP seat IS the home's: census (vi)'s octave move
    ((57, 57, 45, 45, 45), plan_layer.CONTINUITY),          # the DP chose another octave than the home's
    ((53, 53, 53, 41, 41), plan_layer.LADDER),              # a rung moved the DP seat
    ((65, 77, 77, 77, 89), plan_layer.CLEARANCE),           # the render's clearance moved it off the lane
])
def check_the_move_class_reads_down_the_chain(seats: tuple[int, ...], expected: str | None) -> None:
    legacy, home, raw, dp, new = seats
    assert plan_layer.move_class(legacy_seat=legacy, nearest_home=home, dp_raw=raw, dp_seat=dp,
                                 new_seat=new) == expected


# -- the render layer's note arithmetic ------------------------------------------------------------------------------

def _rendered(notes: list[Note], *, refused: bool = False) -> render_layer.Rendered:
    return render_layer.Rendered(cells={} if refused else render_layer.cells(notes, Fraction(1)),
                                 notes=None if refused else len(notes), errors=None if refused else 0,
                                 homes=None if refused else {0: 1, 1: 2}, plan=None,
                                 refusal={"type": "AssertionError", "message_first_line": "x",
                                          "raised_at": "src/x.py:1"} if refused else None)


def check_a_note_lands_in_its_bar_and_voice() -> None:
    got = render_layer.cells([a_note(onset=Fraction(0), voice=0), a_note(onset=Fraction(5, 4), voice=1, pitch=48)],
                             Fraction(1))
    assert got == {(1, 0): Counter({(Fraction(0), 60, Fraction(1, 4)): 1}),
                   (2, 1): Counter({(Fraction(5, 4), 48, Fraction(1, 4)): 1})}


def check_a_note_before_bar_one_is_refused() -> None:
    with pytest.raises(AssertionError, match="before bar 1"):
        render_layer.cells([a_note(onset=Fraction(-1, 4))], Fraction(1))


def check_a_moved_note_counts_once_and_an_added_one_counts_too() -> None:
    a = Counter({(0, 60, 1): 1, (1, 62, 1): 1})
    assert render_layer.changed(a, Counter({(0, 72, 1): 1, (1, 62, 1): 1})) == 1, "one note moved an octave"
    assert render_layer.changed(a, Counter({(0, 60, 1): 1, (1, 62, 1): 1, (2, 64, 1): 1})) == 1, "one added"
    assert render_layer.changed(a, a) == 0
    assert render_layer.in_lane(Counter({(0, 60, 1): 2, (1, 70, 1): 1}), 57, 63) == 2


def _row(*, rendered: bool) -> dict[str, object]:
    return {"bar": 1, "walk_voice": 1, "fig_voice": 0, "rendered": rendered, "lane_lo": 45, "lane_hi": 51}


def check_a_bars_notes_split_walk_from_figure_and_read_the_lane() -> None:
    fig = a_note(onset=Fraction(0), voice=0, pitch=72)
    a = _rendered([fig, a_note(onset=Fraction(0), voice=1, pitch=60), a_note(onset=Fraction(1, 2), voice=1, pitch=50)])
    b = _rendered([fig, a_note(onset=Fraction(0), voice=1, pitch=48), a_note(onset=Fraction(1, 2), voice=1, pitch=50)])
    assert render_layer.bar_notes(_row(rendered=True), a, b) == {
        "notes_changed": 1, "walk_notes_changed": 1, "fig_notes_changed": 0, "peer_notes_before": 2,
        "peer_notes_after": 2, "peer_in_lane_before": 1, "peer_in_lane_after": 2}
    pedal = render_layer.bar_notes(_row(rendered=False), a, b)
    assert (pedal["peer_in_lane_before"], pedal["peer_in_lane_after"], pedal["notes_changed"]) == (None, None, 1)


def check_a_refused_render_leaves_every_note_column_null() -> None:
    a = _rendered([a_note()])
    assert render_layer.bar_notes(_row(rendered=True), a, _rendered([], refused=True)) == dict.fromkeys(
        render_layer.NOTE_COLUMNS)
    got = render_layer.seed_render(a, _rendered([], refused=True), body_end=1)
    assert got["b_refusal"]["raised_at"] == "src/x.py:1" and "notes_changed" not in got


def check_the_seed_render_counts_moved_notes_and_reads_the_close() -> None:
    body = a_note(onset=Fraction(0), voice=1, pitch=60)
    close = a_note(onset=Fraction(2), voice=1, pitch=48)
    a = _rendered([body, close, a_note(onset=Fraction(1), voice=0), a_note(onset=Fraction(1, 2), voice=0)])
    b = _rendered([dataclasses.replace(body, pitch=72), close, a_note(onset=Fraction(1), voice=0),
                   a_note(onset=Fraction(1, 2), voice=0)])
    got = render_layer.seed_render(a, b, body_end=2)
    assert (got["notes_changed"], got["moved_note_share"], got["bars_changed"], got["close_identical"]) == (
        1, 0.25, 1, True)
    moved_close = _rendered([body, dataclasses.replace(close, pitch=36), a_note(onset=Fraction(1), voice=0),
                             a_note(onset=Fraction(1, 2), voice=0)])
    assert render_layer.seed_render(a, moved_close, body_end=2)["close_identical"] is False
    assert got["staff_homes_rank_order"] is True


def check_a_composed_plan_that_is_not_the_plan_layers_is_refused() -> None:
    planned = a_plan(figurations=[a_figuration_spec()])
    played = dataclasses.replace(_rendered([a_note()]), plan=a_plan(figurations=[a_figuration_spec(bars=3)]))
    render_layer.assert_plays(dataclasses.replace(played, plan=planned), planned, which="A")
    render_layer.assert_plays(_rendered([], refused=True), planned, which="B")   # a refused render played nothing
    with pytest.raises(AssertionError, match="differ from the plan layer's"):
        render_layer.assert_plays(played, planned, which="B")


# -- the reporter's counts -------------------------------------------------------------------------------------------

def _bar(*, rendered: bool = True, moved: bool = False, move_class: str | None = None, census: bool | None = None,
         walk: int | None = 0, fig: int | None = 0, notes: int | None = 0) -> dict[str, object]:
    return {"rendered": rendered, "seat_moved": moved, "move_class": move_class, "census_vi_moves": census,
            "walk_notes_changed": walk, "fig_notes_changed": fig, "notes_changed": notes}


def check_the_seed_counts_split_spun_from_pedal_bars() -> None:
    rows = [_bar(moved=True, move_class=plan_layer.LADDER, census=True, walk=3, notes=3),
            _bar(census=False, walk=1, notes=1), _bar(rendered=False, notes=0, walk=0)]
    assert reporter.seed_counts(rows) == {
        "bars": 3, "spun_bars": 2, "bars_moved": 1, "move_classes": {"ladder": 1}, "census_vi_moves": 1,
        "walk_notes_changed": 4, "fig_notes_changed": 0, "pedal_notes_changed": 0}
    refused = reporter.seed_counts([_bar(walk=None, fig=None, notes=None)])
    assert (refused["walk_notes_changed"], refused["pedal_notes_changed"]) == (None, 0)


def _seed(seed: int, *, stage: str = DONE, rungs: list[dict[str, int]] | None = None, fig: int = 0,
          e010: tuple[int, int] = (0, 0),
          render: bool = True) -> dict[str, object]:
    counts = {"fig_notes_changed": fig, "pedal_notes_changed": 0}
    return {"seed": seed, "plan": {"stage_reached": stage, "rungs": rungs or [], "entry_violations": len(rungs or [])},
            "counts": counts if render else None,
            "render": {"a_refusal": None, "b_refusal": None, "e010_a": e010[0], "e010_b": e010[1],
                       "close_identical": True} if render else None}


def check_the_totals_name_each_stops_seeds_and_their_audition_subset() -> None:
    got = reporter.totals([_seed(1, rungs=[{"rung": 1, "residual": 0}]), _seed(2, stage="register", render=False),
                           _seed(3, fig=2, e010=(0, 1)), _seed(4)], audition=(1, 3, 9))
    assert (got["ladder_seeds"], got["refused_seeds"], got["fig_changed_seeds"], got["new_error_seeds"]) == (
        [1], [2], [3], [3])
    assert got["audition_seeds"] == [1, 3]
    assert (got["audition"]["ladder_seeds"], got["audition"]["refused_seeds"],
            got["audition"]["fig_changed_seeds"]) == ([1], [], [3])


# -- one real seed ---------------------------------------------------------------------------------------------------

def _arch_genre_and_slice() -> tuple[str, str]:
    """The genre whose Form is the arch, and the slice its occasion's genres declare."""
    genres = {path.stem: yaml.safe_load(path.read_text(encoding="utf-8")) for path in Path(GENRES_DIR).glob("*.yaml")}
    (genre,) = [name for name, body in genres.items() if body.get("form") == PreludeArchModel.name]
    (slice_name,) = {body["register_slice"] for body in genres.values()
                     if body.get("occasion") == genres[genre]["occasion"] and body.get("register_slice")}
    return genre, slice_name


def check_one_real_seed_reports_every_body_bar_once() -> None:
    genre, slice_name = _arch_genre_and_slice()
    seed = reporter.population_seeds(genre)[0]
    summary, rows = reporter.measure_seed(genre=genre, seed=seed, slice_name=slice_name)
    assert summary["seed"] == seed and summary["plan"]["regime"] == "script"
    if summary["plan"]["stage_reached"] != DONE:   # a refused overlay plan is a measured outcome with no rows
        assert rows == [] and summary["render"] is None
        return
    bars = [row["bar"] for row in rows]
    assert bars == list(range(1, len(bars) + 1)), "every body bar once, in order"
    assert {row["phase"] for row in rows} <= {"HEAD", arch.SPIN, "GATHER", "PEDAL"}
    assert all((row["new_seat"] is None) is (not row["rendered"]) for row in rows), "seats on spun bars only"
    assert summary["counts"]["bars"] == len(rows) and set(summary["render"]) >= {"e010_a", "e010_b"}
