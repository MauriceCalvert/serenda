"""Register frame: the domain types, the artefact loader (happy path + E007 rejects), and the
band-conditioned draw (register_authority_specs.md S4.1, S4.2, S9.1, S12.2 B).

Every reject fixture breaks exactly one rule. The loader rejects run on synthetic artefacts
written to a tmp dir (monkeypatching the mined-dir anchor); the draw runs on the REAL S0 hull
artefact -- the one place a test reads mined numbers, because band-conditioning IS the thing
under test and only the real bimodal prelude marginal exercises it.
"""
import copy
import dataclasses
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand, InnerRank, RegisterEvent,
                                     RegisterFrame, RegisterScript)
from common.testing.dto_builders import a_scoring
from planner import register_frame_load
from planner.register_frame_draw import draw_frame, _feasibility_violations
from planner.register_frame_load import load_register_frame


# ---- domain type invariants -------------------------------------------------

def check_non_exchange_event_may_not_permute_material() -> None:
    with pytest.raises(AssertionError, match="only exchange permutes"):
        RegisterEvent(kind="entry", onset=Fraction(0), carriage={0: ("a", "b")})
    RegisterEvent(kind="exchange", onset=Fraction(0), carriage={0: ("a", "b"), 1: ("b", "a")})


def check_frame_voice_keys_must_agree() -> None:
    with pytest.raises(AssertionError, match="voice keys disagree"):
        RegisterFrame(home={0: HomeBand(70.0, 2)}, shape={0: "flat", 1: "flat"},
                      opening={0: 0}, apex=ApexSpan(1, 4, {0: 80}),
                      gather=__gather(), home_shift=None)


def check_window_needs_an_onset_at_an_event_bar() -> None:
    script = RegisterScript(bars={0: (BarWindow(60, 55, 65), BarWindow(60, 55, 65))},
                            events=(RegisterEvent(kind="entry", onset=Fraction(1),
                                                  carriage={0: ("x", "x")}),))
    bl = Fraction(1)
    assert script.window(voice=0, bar=1, bar_length=bl) is not None       # bar 1 has no event
    with pytest.raises(AssertionError, match="needs an onset"):
        script.window(voice=0, bar=2, bar_length=bl)                      # bar 2 carries the entry
    assert script.window(voice=0, bar=2, bar_length=bl, onset=Fraction(1)) is not None


def check_window_guard_maps_events_to_bars_at_a_non_unit_bar_length() -> None:
    """The event-bar guard uses `event_bar`, not a hard-coded unit bar (#0342): at bar_length 2 an
    event at onset 2 lands in bar 2, and a None-onset read of bar 2 must still refuse. Falsifiable:
    the old `bar_lo <= onset < bar_lo + 1` guard treated bar 2 as [1, 2) and MISSED the onset-2
    event, wrongly allowing the read."""
    bl = Fraction(2)
    script = RegisterScript(bars={0: (BarWindow(60, 55, 65), BarWindow(60, 55, 65))},
                            events=(RegisterEvent(kind="entry", onset=Fraction(2),
                                                  carriage={0: ("x", "x")}),))
    with pytest.raises(AssertionError, match="needs an onset"):
        script.window(voice=0, bar=2, bar_length=bl)                      # event at onset 2 -> bar 2
    assert script.window(voice=0, bar=1, bar_length=bl) is not None       # bar 1 is clean


def check_tacet_is_never_forward_filled() -> None:
    script = RegisterScript(bars={0: (BarWindow(60, 55, 65), None, BarWindow(60, 55, 65))},
                            events=())
    assert script.window(voice=0, bar=2, bar_length=Fraction(1)) is None  # a rest has no register


# ---- loader: happy path -----------------------------------------------------

def check_real_artefacts_load() -> None:
    preludes = load_register_frame(slice_name="preludes")
    assert preludes.population == len(preludes.movements) >= 16
    assert preludes.floor_exception is None
    inventions = load_register_frame(slice_name="inventions")
    assert inventions.floor_exception                            # under-floor, exempted


def check_null_opening_and_gather_impute_to_zero() -> None:
    art = load_register_frame(slice_name="preludes")
    assert any(m.params["top"].gather == 0.0 or m.params["bass"].opening == 0.0 for m in art.movements)


# ---- loader: E007 rejects ---------------------------------------------------

def _dump(tmp_path, monkeypatch, data) -> None:
    slice_dir = tmp_path / "s"
    slice_dir.mkdir()
    (slice_dir / "register_frame.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
    monkeypatch.setattr(register_frame_load, "_MINED_DIR", tmp_path)


def _valid(**over) -> dict:
    voice = {"home": 70.0, "home_sd": 4.0, "shape": "flat", "apex_h": 12.0, "apex_frac": 0.5,
             "opening": None, "gather": None, "half_delta": 0.0}
    low = dict(voice, home=54.0)
    movement = {"id": 1, "work": "BWV 1", "bars": 30,
                "ranks": {"top": dict(voice), "bass": dict(low)}, "gap_q": {"top_bass": [8.0, 16.0, 24.0]}}
    data = {"corpus_stamp": {"schema": "canonical", "db_label": "canonical.db",
                             "derivations": ["load@2.0.0@t"]},
            "schema": "ranks", "slice": "s", "population": 2, "ranks": ["top", "bass"], "apex_h_log_slope": 1.0,
            "floor_exception": "test",
            "movements": [dict(movement), dict(movement, id=2, work="BWV 2")],
            "seam_bounds": {k: {"p50": 2.0, "p95": 8.0, "p99": 13.0, "n": 100, "trusted": True}
                            for k in ("continuation", "entry", "sequence_walk", "exchange",
                                      "gather")},
            "dispersion": {"home_top": 0.6, "home_bass": 0.6, "apex_h_top": 0.6,
                           "opening_top": 0.6}}
    data.update(over)
    return data


def check_loader_rejects_a_repeated_key(tmp_path, monkeypatch) -> None:
    """S1.0 C22: a repeated key silently overrides the first under plain safe_load; the loader refuses it."""
    _dump(tmp_path, monkeypatch, _valid())
    path = tmp_path / "s" / "register_frame.yaml"
    path.write_text(path.read_text(encoding="utf-8") + "population: 3\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="duplicate key 'population'"):
        load_register_frame(slice_name="s")


def check_loader_rejects_an_unknown_top_key(tmp_path, monkeypatch) -> None:
    _dump(tmp_path, monkeypatch, _valid(surprise=1))
    with pytest.raises(AssertionError, match="keys"):
        load_register_frame(slice_name="s")


def check_loader_rejects_under_floor_without_exception(tmp_path, monkeypatch) -> None:
    data = _valid()
    del data["floor_exception"]
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="floor_exception"):
        load_register_frame(slice_name="s")


def check_loader_rejects_missing_dispersion(tmp_path, monkeypatch) -> None:
    data = _valid()
    del data["dispersion"]
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="keys"):
        load_register_frame(slice_name="s")


def check_loader_rejects_a_slice_dominated_by_one_work(tmp_path, monkeypatch) -> None:
    """The quote gate's load-time bound (S6.7): with one work holding every row, the hull blend
    cannot draw from two works. Its only other enforcement was the refused planner_axes parser."""
    data = _valid()
    data["movements"][1]["work"] = data["movements"][0]["work"]
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="HULL_MAX_WORK_SHARE"):
        load_register_frame(slice_name="s")


def check_loader_rejects_a_missing_movement_key(tmp_path, monkeypatch) -> None:
    data = _valid()
    del data["movements"][0]["gap_q"]
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="keys"):
        load_register_frame(slice_name="s")


def check_loader_rejects_an_extra_rank_key(tmp_path, monkeypatch) -> None:
    """An inner-rank field on a 2-rank artefact is refused: those fields exist iff len(ranks) >= 3 (RQ14)."""
    data = _valid()
    data["movements"][0]["ranks"]["top"]["reach"] = [-4.0, 6.0]
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="keys"):
        load_register_frame(slice_name="s")


def check_loader_rejects_rank_names_that_disagree_with_the_rows(tmp_path, monkeypatch) -> None:
    data = _valid()
    data["movements"][0]["ranks"] = {"top": data["movements"][0]["ranks"]["top"],
                                     "low": data["movements"][0]["ranks"]["bass"]}
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="ranks"):
        load_register_frame(slice_name="s")


@pytest.mark.parametrize("ranks", [["bass", "top"], ["top"], ["top", "mid"], ["top", "top", "bass"]])
def check_loader_rejects_ranks_not_ordered_top_to_bass(tmp_path, monkeypatch, ranks) -> None:
    _dump(tmp_path, monkeypatch, _valid(ranks=ranks))
    with pytest.raises(AssertionError, match="ordered top -> bass|must be distinct"):
        load_register_frame(slice_name="s")


@pytest.mark.parametrize("mutate", [lambda m: m.pop("id"), lambda m: m.update(movement=["BWV", "1", 1])],
                         ids=["no identity", "two identities"])
def check_loader_rejects_a_row_naming_its_movement_twice_or_not_at_all(tmp_path, monkeypatch, mutate) -> None:
    data = _valid()
    mutate(data["movements"][0])
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="exactly one of"):
        load_register_frame(slice_name="s")


_THREE_RANK = Path(__file__).resolve().parents[1] / "data" / "mined" / "nvoice" / "frame_ranks_3v" / "register_frame_ranks.yaml"


def _three_rank() -> dict:
    return yaml.safe_load(_THREE_RANK.read_text(encoding="utf-8"))


def check_the_staged_three_rank_artefact_loads_and_agrees_with_its_s0_reader(monkeypatch) -> None:
    """One `schema: ranks` loader at every N (RQ14): the staged 3-rank artefact loads here, its inner-rank fields
    required and read, and EVERY value it shares with its S0 reader (tools/register_frame_ranks_load.py) is that
    reader's -- `opening`/`gather` null imputed to 0.0 here, None there."""
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "tools"))
    import register_frame_ranks_load as s0
    ours = register_frame_load.parse_register_frame(raw=_three_rank(), source=str(_THREE_RANK))
    theirs = s0.load_rank_frame(_THREE_RANK)
    assert (ours.ranks, ours.population, ours.apex_h_log_slope, ours.floor_exception, ours.dispersion) == (
        theirs.ranks, theirs.population, theirs.apex_h_log_slope, theirs.floor_exception, theirs.dispersion)
    assert len(ours.ranks) == 3 and ours.seam_bounds == {}
    assert {r: {k: (v.p50, v.p95, v.p99, v.n, v.trusted) for k, v in kinds.items()}
            for r, kinds in ours.rank_seam_bounds.items()} == {
        r: {k: (v.p50, v.p95, v.p99, v.n, v.trusted) for k, v in kinds.items()} for r, kinds in theirs.seam_bounds.items()}
    assert {s: (f.companion_companion, f.companion_runner) for s, f in ours.floors.items()} == {
        s: (f.companion_companion, f.companion_runner) for s, f in theirs.floors.items()}
    for mine, s0_row in zip(ours.movements, theirs.movements, strict=True):
        assert mine.movement is not None and mine.movement_id is None
        assert (mine.work, mine.bars, mine.metre, dict(mine.gap_q), mine.state_bars, mine.state_homes, mine.phi) == (
            s0_row.work, s0_row.bars, s0_row.metre, dict(s0_row.gap_q), s0_row.state_bars, s0_row.state_homes,
            s0_row.phi)
        for rank in ours.ranks:
            a, b = mine.params[rank], s0_row.ranks[rank]
            assert (a.home, a.home_sd, a.shape, a.apex_h, a.apex_frac, a.half_delta, a.bar_median_home, a.reach) == (
                b.home, b.home_sd, b.shape, b.apex_h, b.apex_frac, b.half_delta, b.bar_median_home, b.reach)
            assert (a.opening, a.gather) == (0.0 if b.opening is None else b.opening, 0.0 if b.gather is None else b.gather)


def _without(path: tuple, raw: dict) -> dict:
    node = raw
    for key in path[:-1]:
        node = node[key]
    del node[path[-1]]
    return raw


@pytest.mark.parametrize("path", [
    ("floors",), ("movements", 0, "phi"), ("movements", 0, "metre"), ("movements", 0, "state_homes"),
    ("movements", 0, "ranks", "mid", "reach"), ("movements", 0, "ranks", "top", "bar_median_home"),
    ("movements", 0, "gap_q", "outer"),
], ids=lambda p: ".".join(str(k) for k in p))
def check_a_three_rank_artefact_missing_an_inner_field_is_refused(path) -> None:
    with pytest.raises(AssertionError, match="keys"):
        register_frame_load.parse_register_frame(raw=_without(path, _three_rank()), source="3-rank")


def check_a_three_rank_artefact_with_corpus_wide_seam_bounds_is_refused() -> None:
    raw = _three_rank()
    raw["seam_bounds"] = raw["seam_bounds"]["top"]
    with pytest.raises(AssertionError, match="keys"):
        register_frame_load.parse_register_frame(raw=raw, source="3-rank, flat bounds")


@pytest.mark.parametrize("stray", [
    lambda d: d.update(floors={}), lambda d: d["movements"][0].update(metre="4/4"),
    lambda d: d["movements"][0].update(phi={}), lambda d: d["movements"][0]["gap_q"].update(outer=[1.0, 2.0, 3.0]),
    lambda d: d["movements"][0]["ranks"]["bass"].update(bar_median_home=54.0),
], ids=["floors", "row metre", "row phi", "outer gap", "rank bar_median_home"])
def check_a_two_rank_artefact_with_an_inner_field_is_refused(tmp_path, monkeypatch, stray) -> None:
    data = _valid()
    stray(data)
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="keys"):
        load_register_frame(slice_name="s")


@pytest.mark.parametrize("bound, match", [
    ({"p50": None, "p95": None, "p99": None, "n": 0, "trusted": True}, "false if n=0"),
    ({"p50": 2.0, "p95": None, "p99": 13.0, "n": 10, "trusted": True}, "measured one all three"),
    ({"p50": None, "p95": None, "p99": None, "n": 0, "trusted": False}, "every corpus-wide seam kind is measured"),
], ids=["empty but trusted", "partial quantiles", "empty corpus-wide kind"])
def check_loader_rejects_a_bad_seam_bound(tmp_path, monkeypatch, bound, match) -> None:
    data = _valid()
    data["seam_bounds"]["exchange"] = bound
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match=match):
        load_register_frame(slice_name="s")


@pytest.mark.parametrize("mutate, match", [
    (lambda d: d["movements"][0]["ranks"]["top"].update(apex_frac=1.5), "apex_frac"),
    (lambda d: d["movements"][0]["ranks"]["top"].update(home=float("nan")), "finite"),
    (lambda d: d["movements"][0].update(bars=-3), "count"),
    (lambda d: d["movements"][0]["gap_q"].update(top_bass=[16.0, 8.0, 24.0]), "ascend"),
    (lambda d: d["movements"][1].update(id=1), "appears twice"),
    (lambda d: d["movements"][0].update(work=""), "work must name"),
], ids=["apex_frac out of range", "non-finite", "negative count", "descending gap", "duplicate id", "empty work"])
def check_loader_rejects_a_bad_value(tmp_path, monkeypatch, mutate, match) -> None:
    data = _valid()
    mutate(data)
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match=match):
        load_register_frame(slice_name="s")


def check_a_triple_that_disagrees_with_its_work_is_refused() -> None:
    raw = _three_rank()
    raw["movements"][0]["work"] = "BWV 999"
    with pytest.raises(AssertionError, match="does not name movement"):
        register_frame_load.parse_register_frame(raw=raw, source="3-rank, wrong work")


def check_the_frame_refuses_an_inner_rank_that_is_not_framed_or_is_outer() -> None:
    """RegisterFrame.inner (S1.0 C9): an inner rank is a framed, non-outer voice."""
    inner_rank = InnerRank(phi={"top": 0.5}, reach=(-4.0, 6.0), adjacent_gap_q={"top_mid": (3.0, 6.0, 10.0)})
    three = RegisterFrame(home={0: HomeBand(70.0, 2), 1: HomeBand(62.0, 2), 2: HomeBand(50.0, 2)},
                          shape={0: "flat", 1: "flat", 2: "flat"}, opening={0: 0, 1: 0, 2: 0},
                          apex=ApexSpan(bar_lo=1, bar_hi=8, midi_by_voice={0: 80, 1: 72, 2: 60}),
                          gather=GatherSpec(bars_from_end=3, target_by_voice={0: 70, 1: 62, 2: 50}), home_shift=None)
    assert dataclasses.replace(three, inner={1: inner_rank}).inner == {1: inner_rank}
    for bad in ({0: inner_rank}, {2: inner_rank}, {5: inner_rank}):
        with pytest.raises(AssertionError, match="inner ranks"):
            dataclasses.replace(three, inner=bad)


def check_the_contracted_axes_are_home_per_rank_and_the_top_ranks_apex_and_opening() -> None:
    """Only HOME (per rank), the top rank's APEX and OPENING are quantile-drawn; everything else reuses the
    HULL point (operator ruling Q1)."""
    from planner.register_frame_axes import register_axes
    axes = register_axes(artefact=load_register_frame(slice_name="preludes"))
    assert {d.name for d in axes.axes if d.draw == "quantile"} == {
        "home_top", "home_bass", "apex_h_res_top", "opening_top"}
    assert {d.draw for d in axes.axes} == {"quantile", "blend"}


def check_loader_rejects_a_bad_shape_class(tmp_path, monkeypatch) -> None:
    data = _valid()
    data["movements"][0]["ranks"]["top"]["shape"] = "soaring"
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="shape"):
        load_register_frame(slice_name="s")


# ---- the band-conditioned draw ----------------------------------------------

def check_home_stays_in_band_and_excludes_the_lute_mode() -> None:
    scoring = a_scoring()
    homes = [draw_frame(scoring=scoring, slice_name="preludes", total_bars=40, seed=s).home[0].centre
             for s in range(1, 25)]
    lo, hi = scoring.assignments[0].planning_low(), scoring.assignments[0].planning_high()
    assert all(lo <= h <= hi for h in homes)
    assert not any(h < 64 for h in homes), f"a lute-low home leaked through: {[h for h in homes if h < 64]}"


def check_the_draw_preserves_variety() -> None:
    homes = [draw_frame(scoring=a_scoring(), slice_name="preludes", total_bars=40, seed=s).home[0].centre
             for s in range(1, 25)]
    assert max(homes) - min(homes) > 3.0, "the band-nearest mode still spans a real range"


def check_apex_is_detrended_by_length() -> None:
    short = draw_frame(scoring=a_scoring(), slice_name="preludes", total_bars=16, seed=5)
    longer = draw_frame(scoring=a_scoring(), slice_name="preludes", total_bars=180, seed=5)
    # same seed -> same residual quantile; the log-length trend lifts the longer piece's apex
    assert longer.apex.midi_by_voice[0] - longer.home[0].centre > \
        short.apex.midi_by_voice[0] - short.home[0].centre


def check_apex_never_exceeds_the_compass_and_home_shift_is_none() -> None:
    scoring = a_scoring()
    for seed in range(1, 25):
        frame = draw_frame(scoring=scoring, slice_name="preludes", total_bars=40, seed=seed)
        assert frame.home_shift is None
        for voice in frame.home:
            assert frame.apex.midi_by_voice[voice] <= scoring.voice_compass()[voice][1]


# ---- rung-0 feasibility rejects (S12.2 B.5; finding #0335 / #0338) ----------

def check_feasibility_flags_an_over_ceiling_apex() -> None:
    """The rung-0 apex check is LIVE, not dead code: an apex above the voice compass ceiling is
    reported. It went unreported while draw_frame silently min()-clamped the apex to the ceiling
    at construction, so the check could never fire (finding #0335)."""
    scoring = a_scoring()
    ceiling = scoring.voice_compass()[0][1]
    frame = RegisterFrame(
        home={0: HomeBand(70.0, 2), 1: HomeBand(54.0, 2)},
        shape={0: "flat", 1: "flat"}, opening={0: 0, 1: 0},
        apex=ApexSpan(1, 40, {0: ceiling + 5, 1: 60}),
        gather=GatherSpec(bars_from_end=3, target_by_voice={0: 68, 1: 47}), home_shift=None)
    violations = _feasibility_violations(frame=frame, scoring=scoring, total_bars=40)
    assert any("apex v0" in v and "over ceiling" in v for v in violations), violations


def check_draw_frame_throws_when_the_apex_is_unattainable(tmp_path, monkeypatch) -> None:
    """Must-reject (E007): an apex the compass cannot hold is redrawn on a sub-seed a bounded
    number of times and then THROWN with the field named -- never silently clamped to the ceiling
    (S12.2 B.5, finding #0335). A synthetic artefact whose upper apex_h is far above any compass
    forces the reject on every sub-seed. Needs >= HULL_BLEND_K (3) movements for the simplex blend."""
    data = _valid()
    data["movements"] = [dict(copy.deepcopy(data["movements"][0]), id=i, work=f"BWV {i}")
                         for i in (1, 2, 3)]     # distinct works: the blend bounds one work's share
    data["population"] = len(data["movements"])
    for movement in data["movements"]:
        movement["ranks"]["top"]["apex_h"] = 200.0       # apex ~ home + ~200 + trend, over any hi
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="apex v0.*over ceiling"):
        draw_frame(scoring=a_scoring(), slice_name="s", total_bars=40, seed=1)


def __gather():
    return GatherSpec(bars_from_end=3, target_by_voice={0: 60})
