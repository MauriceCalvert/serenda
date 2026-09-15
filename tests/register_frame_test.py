"""Register frame: the domain types, the artefact loader (happy path + E007 rejects), and the
band-conditioned draw (register_authority_specs.md S4.1, S4.2, S9.1, S12.2 B).

Every reject fixture breaks exactly one rule. The loader rejects run on synthetic artefacts
written to a tmp dir (monkeypatching the mined-dir anchor); the draw runs on the REAL S0 hull
artefact -- the one place a test reads mined numbers, because band-conditioning IS the thing
under test and only the real bimodal prelude marginal exercises it.
"""
import copy
from fractions import Fraction

import pytest
import yaml

from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand, RegisterEvent,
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
    assert any(m.upper.gather == 0.0 or m.lower.opening == 0.0 for m in art.movements)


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
                "voices": {"upper": dict(voice), "lower": dict(low)}, "gap_q": [8.0, 16.0, 24.0]}
    data = {"corpus_stamp": {"schema": "canonical", "db_label": "canonical.db",
                             "derivations": ["load@2.0.0@t"]},
            "slice": "s", "population": 2, "apex_h_log_slope": 1.0,
            "floor_exception": "test",
            "movements": [dict(movement), dict(movement, id=2, work="BWV 2")],
            "seam_bounds": {k: {"p50": 2.0, "p95": 8.0, "p99": 13.0, "n": 100, "trusted": True}
                            for k in ("continuation", "entry", "sequence_walk", "exchange",
                                      "gather")},
            "dispersion": {"home_upper": 0.6, "home_lower": 0.6, "apex_h_upper": 0.6,
                           "opening_upper": 0.6}}
    data.update(over)
    return data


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


def check_loader_rejects_a_bad_shape_class(tmp_path, monkeypatch) -> None:
    data = _valid()
    data["movements"][0]["voices"]["upper"]["shape"] = "soaring"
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
        movement["voices"]["upper"]["apex_h"] = 200.0     # apex ~ home + ~200 + trend, over any hi
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="apex v0.*over ceiling"):
        draw_frame(scoring=a_scoring(), slice_name="s", total_bars=40, seed=1)


def __gather():
    return GatherSpec(bars_from_end=3, target_by_voice={0: 60})
