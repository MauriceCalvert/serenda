"""The praeludium's drawn bass (design_c3.md S6.4, S12; design C, `output/nvoice_parts/bass/design_c.md`):
`planner.leapbass_rhythm` and `common.domain_leapbass`.

Every check runs on a SYNTHETIC artefact written to tmp_path (E008: no golden output) -- the hull, the runs, the
restatement, the floor, the streams and the loader's refusals are properties of the draw, not of Bach's numbers.
Must-rejects: a run that switches model; a later bar that keeps (or drops) the previous rhythm against its coin; a
running-bass model drawn; a run taking a model smaller than itself while a larger one is in the hull; a bar outside
every run read; overlapping runs; a run drawing a model outside the hull.
"""
import json
from pathlib import Path

import pytest

from axis_draw.axis_streams import axis_rng
from common.constants_figuration import FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_LEAPBASS
from common.constants_planner_axes import (
    AXIS_SALTS, HULL_BLEND_K, HULL_MAX_WEIGHT, HULL_MIN_POPULATION, SEED_AXIS_LEAPBASS_BAR_SALT,
    SEED_AXIS_LEAPBASS_HULL_SALT, SEED_AXIS_LEAPBASS_UNIT_SALT,
)
from common.domain import FigurationSpec
from common.domain_leapbass import BassOnset, BassRun, LeapBassGrammar
from planner.leapbass_population import population, restate_rate, rhythm
from planner.leapbass_rhythm import bass_runs, draw_leapbass, stamp_leapbass_grammar

_STAMP: dict = {"schema": "canonical", "db_label": "canonical.db", "derivations": ["load@2.0.0@2026-09-21"]}
# Each synthetic model's rhythms, in stored order: A A B A B B A B -- 2 of 7 consecutive pairs restate.
_ORDER: str = "AABABBAB"
_RATE: float = 2 / 7


def _units(model: int, slots: int, *, count: int = len(_ORDER), running: bool = False) -> list:
    """Model *model*'s units: rhythm A strikes the downbeat, B the downbeat and mid-bar; every move is +-model, so a
    unit names its model. A RUNNING model strikes every 16th."""
    if running:
        return [[[s, False, model] for s in range(slots)] for _u in range(count)]
    rhythms = {"A": [0], "B": [0, slots // 2]}
    return [[[s, False, model if k % 2 else -model] for s in rhythms[_ORDER[k % len(_ORDER)]]] for k in range(count)]


def _artefact(*, n34: int = HULL_MIN_POPULATION, n68: int = HULL_MIN_POPULATION - 7, works: int | None = None,
              floor_exceptions: dict | None = None, small: int = 0, running: int = 0) -> dict:
    """*n34* 3/4 models (the first *small* of them 2 units long) plus *running* running-bass 3/4 models, and *n68*
    6/8 models; *works* distinct works among the 3/4 ones (default: all)."""
    models: dict = {}
    for i in range(n34):
        work = 900 + (i if works is None else i % works)
        units = _units(i + 1, 12, count=2 if i < small else len(_ORDER))
        models[f"PRAE:{work}.{i + 1}"] = {"group": "PRAE", "metre": [3, 4], "units": {"3/4": units}}
    for i in range(running):
        models[f"TOCC:{800 + i}.1"] = {"group": "TOCC", "metre": [3, 4],
                                       "units": {"3/4": _units(500 + i, 12, count=40, running=True)}}
    for i in range(n68):
        models[f"WTC:{850 + i}.1"] = {"group": "WTC", "metre": [6, 8], "units": {"6/8": _units(i + 1, 12)}}
    return {"meta": {"corpus": _STAMP, "groups": {}, "census": {}},
            "floor_exceptions": floor_exceptions or {}, "models": models}


def _write(tmp_path: Path, raw: dict) -> Path:
    path = tmp_path / "leapbass_bar_rhythm.yaml"
    path.write_text(json.dumps(raw), encoding="utf-8")
    return path


def _span(start: int, family: str, bars: int = 4) -> FigurationSpec:
    return FigurationSpec(start_bar=start, bars=bars, from_key="C", progression=(1, 4, 5, 1), figure_family=family)


def _model_of(unit: tuple[BassOnset, ...]) -> int:
    return abs(unit[0].move)


# ---- the streams and the hull ----------------------------------------------

def check_the_three_salts_are_axis_salts_and_distinct() -> None:
    salts = (SEED_AXIS_LEAPBASS_HULL_SALT, SEED_AXIS_LEAPBASS_BAR_SALT, SEED_AXIS_LEAPBASS_UNIT_SALT)
    assert all(s in AXIS_SALTS for s in salts) and len(set(salts)) == 3
    assert len(set(AXIS_SALTS)) == len(AXIS_SALTS)


def check_the_same_seed_draws_the_same_bars(tmp_path: Path) -> None:
    path = _write(tmp_path, _artefact())
    runs = ((1, 10), (13, 8))
    first = draw_leapbass(seed=11, metre=(3, 4), total_bars=24, runs=runs, path=path)
    assert first == draw_leapbass(seed=11, metre=(3, 4), total_bars=24, runs=runs, path=path)
    assert first != draw_leapbass(seed=12, metre=(3, 4), total_bars=24, runs=runs, path=path)


def check_the_hull_is_k_models_spanning_two_works(tmp_path: Path) -> None:
    """14 of 16 models share one work: every hull still spans two."""
    raw = _artefact()
    names = sorted(raw["models"])
    for name in names[:14]:
        model = raw["models"].pop(name)
        raw["models"][f"PRAE:999.{name.split('.')[1]}"] = model
    path = _write(tmp_path, raw)
    for seed in range(200):
        grammar = draw_leapbass(seed=seed, metre=(3, 4), total_bars=4, runs=((1, 4),), path=path)
        assert len(grammar.models) == HULL_BLEND_K
        assert len({m.split(":")[1].split(".")[0] for m in grammar.models}) >= 2, grammar.models
        assert max(grammar.weights) <= HULL_MAX_WEIGHT


def check_a_later_run_never_shifts_an_earlier_one(tmp_path: Path) -> None:
    """A draw with a later run added (and more bars) keeps the earlier run's bars and model exactly."""
    path = _write(tmp_path, _artefact())
    for seed in range(50):
        short = draw_leapbass(seed=seed, metre=(3, 4), total_bars=9, runs=((2, 6),), path=path)
        long = draw_leapbass(seed=seed, metre=(3, 4), total_bars=20, runs=((2, 6), (10, 8)), path=path)
        assert short.bars[:9] == long.bars[:9] and short.runs[0] == long.runs[0] and short.models == long.models


# ---- one model per run, its own restatement --------------------------------

def check_a_run_draws_every_bar_from_its_one_model(tmp_path: Path) -> None:
    path = _write(tmp_path, _artefact())
    for seed in range(40):
        grammar = draw_leapbass(seed=seed, metre=(3, 4), total_bars=30, runs=((1, 8), (11, 8), (21, 8)), path=path)
        for run in grammar.runs:
            assert run.model in grammar.models
            wanted = int(run.model.split(".")[1])
            assert {_model_of(grammar.bar_unit(b)) for b in range(run.start, run.start + run.bars)} == {wanted}, run


def check_a_later_bar_restates_exactly_where_its_coin_falls_under_the_models_rate(tmp_path: Path) -> None:
    """Every synthetic model holds both rhythms, so the coin alone decides: under the rate the bar keeps the previous
    bar's rhythm, else it takes the other."""
    path = _write(tmp_path, _artefact())
    kept = changed = 0
    for seed in range(60):
        grammar = draw_leapbass(seed=seed, metre=(3, 4), total_bars=16, runs=((1, 16),), path=path)
        coin_rng = axis_rng(seed=seed, salt=SEED_AXIS_LEAPBASS_UNIT_SALT)
        coins = [coin_rng.random() for _b in range(16)]
        for bar in range(2, 17):
            same = rhythm(grammar.bar_unit(bar)) == rhythm(grammar.bar_unit(bar - 1))
            assert same == (coins[bar - 1] < _RATE), (seed, bar, coins[bar - 1])
            kept, changed = kept + same, changed + (not same)
    assert kept and changed


def check_a_running_bar_is_never_drawn_even_from_a_slower_model(tmp_path: Path) -> None:
    """Design C.1 (G_4 b5's trill): every model mixes its slower units with one RUNNING bar; no drawn bar runs."""
    raw = _artefact()
    for model in raw["models"].values():
        for key, units in model["units"].items():
            units.append([[s, False, 3] for s in range(12)])
    path = _write(tmp_path, raw)
    for seed in range(40):
        grammar = draw_leapbass(seed=seed, metre=(3, 4), total_bars=12, runs=((1, 12),), path=path)
        assert all(len(grammar.bar_unit(b)) * 2 < 12 for b in range(1, 13))


def check_a_running_bass_model_is_never_drawn(tmp_path: Path) -> None:
    """Twelve running models of 40 units each would dominate a unit-weighted hull; none is in the population."""
    path = _write(tmp_path, _artefact(running=12))
    assert all(not n.startswith("TOCC:") for n, _u in population(metre=(3, 4), path=path))
    for seed in range(30):
        grammar = draw_leapbass(seed=seed, metre=(3, 4), total_bars=8, runs=((1, 8),), path=path)
        assert all(not m.startswith("TOCC:") for m in grammar.models)


def check_a_runs_model_is_drawn_by_hull_weight_times_its_coverage(tmp_path: Path) -> None:
    """Half the models hold 2 units: under a 6-bar run a 2-unit hull model keeps a third of its weight (it covers 2
    of 6 bars), never the argmax of the hull. The share of small picks matches the coverage-weighted expectation and
    stays well under the raw-weight share a draw blind to coverage would give."""
    path = _write(tmp_path, _artefact(n34=HULL_MIN_POPULATION + 8, small=HULL_MIN_POPULATION))
    picks = expected = raw = 0.0
    seeds = 400
    for seed in range(seeds):
        grammar = draw_leapbass(seed=seed, metre=(3, 4), total_bars=6, runs=((1, 6),), path=path)
        small = [int(m.split(".")[1]) <= HULL_MIN_POPULATION for m in grammar.models]
        cover = [w * (2 / 6 if s else 1.0) for w, s in zip(grammar.weights, small)]
        expected += sum(c for c, s in zip(cover, small) if s) / sum(cover)
        raw += sum(w for w, s in zip(grammar.weights, small) if s)
        picks += small[grammar.models.index(grammar.runs[0].model)]
    assert abs(picks - expected) / seeds < 0.07, (picks / seeds, expected / seeds)
    assert expected / seeds < raw / seeds - 0.1, (expected / seeds, raw / seeds)


def check_the_restate_rate_is_the_models_own() -> None:
    a = (BassOnset(slot=0, detached=False, move=1),)
    b = (BassOnset(slot=0, detached=False, move=1), BassOnset(slot=6, detached=False, move=-1))
    assert restate_rate((a, a, b, a, b, b, a, b)) == pytest.approx(2 / 7)
    assert restate_rate((a, a, a)) == 1.0
    assert restate_rate((a,)) == 1.0                    # one unit: it can only restate
    assert restate_rate((a, b, a, b)) == 0.0


def check_bass_runs_join_contiguous_leaping_spans_only() -> None:
    spans = [_span(1, FIGURE_FAMILY_LEAPBASS, 3), _span(4, FIGURE_FAMILY_LEAPBASS, 2), _span(6, FIGURE_FAMILY_DIALOGUE, 2),
             _span(8, FIGURE_FAMILY_LEAPBASS, 4)]
    assert bass_runs(spans, total_bars=11) == ((1, 5), (8, 4))


# ---- the floor (S6.2 Q1) ---------------------------------------------------

def check_a_metre_under_the_floor_draws_nothing(tmp_path: Path) -> None:
    path = _write(tmp_path, _artefact())
    assert population(metre=(6, 8), path=path) is None
    assert draw_leapbass(seed=1, metre=(6, 8), total_bars=8, runs=((1, 8),), path=path) is None
    assert population(metre=(2, 4), path=path) is None          # no model at all


def check_a_floor_exception_admits_the_metre(tmp_path: Path) -> None:
    path = _write(tmp_path, _artefact(floor_exceptions={"6/8": "operator-ruling-test"}))
    assert len(population(metre=(6, 8), path=path)) == HULL_MIN_POPULATION - 7
    assert draw_leapbass(seed=1, metre=(6, 8), total_bars=8, runs=((1, 8),), path=path) is not None


def check_a_population_at_the_floor_draws(tmp_path: Path) -> None:
    path = _write(tmp_path, _artefact(n34=HULL_MIN_POPULATION))
    assert len(population(metre=(3, 4), path=path)) == HULL_MIN_POPULATION


def check_a_population_of_one_work_is_refused(tmp_path: Path) -> None:
    path = _write(tmp_path, _artefact(works=1))
    with pytest.raises(AssertionError, match="two works"):
        population(metre=(3, 4), path=path)


# ---- the stamp -------------------------------------------------------------

def check_a_piece_without_a_leaping_bass_touches_no_file(tmp_path: Path) -> None:
    spans = [_span(1, FIGURE_FAMILY_DIALOGUE)]
    out = stamp_leapbass_grammar(spans=spans, seed=1, metre=(3, 4), total_bars=8, path=tmp_path / "absent.yaml")
    assert out is spans


def check_every_leaping_bass_span_carries_the_draw_over_its_runs(tmp_path: Path) -> None:
    path = _write(tmp_path, _artefact())
    spans = [_span(1, FIGURE_FAMILY_LEAPBASS), _span(5, FIGURE_FAMILY_DIALOGUE), _span(9, FIGURE_FAMILY_LEAPBASS)]
    out = stamp_leapbass_grammar(spans=spans, seed=5, metre=(3, 4), total_bars=12, path=path)
    want = draw_leapbass(seed=5, metre=(3, 4), total_bars=12, runs=((1, 4), (9, 4)), path=path)
    assert out[0].leapbass_grammar == want and out[2].leapbass_grammar == want
    assert out[1] == spans[1] and out[1].leapbass_grammar is None
    with pytest.raises(AssertionError, match="not drawn"):
        want.bar_unit(6)                                         # the dialogue's bar: outside every run


def check_a_floor_refused_metre_stamps_nothing(tmp_path: Path) -> None:
    path = _write(tmp_path, _artefact())
    spans = [_span(1, FIGURE_FAMILY_LEAPBASS)]
    assert stamp_leapbass_grammar(spans=spans, seed=5, metre=(6, 8), total_bars=4, path=path) is spans


# ---- the grammar's own refusals --------------------------------------------

_HULL: tuple[str, ...] = ("PRAE:921.1", "PRAE:922.1", "WTC:851.1")


def _grammar(**over: object) -> LeapBassGrammar:
    base = dict(models=_HULL, weights=(0.3, 0.3, 0.4), bars=((BassOnset(slot=0, detached=False, move=None),),),
                bar_slots=12, runs=(BassRun(start=1, bars=1, model=_HULL[0]),))
    return LeapBassGrammar(**{**base, **over})


def check_a_valid_grammar_reads_its_bars() -> None:
    assert _grammar().bar_unit(1) == (BassOnset(slot=0, detached=False, move=None),)


def check_a_weight_above_the_cap_is_refused() -> None:
    with pytest.raises(AssertionError, match="HULL_MAX_WEIGHT"):
        _grammar(weights=(0.2, 0.2, 0.6))


def check_weights_not_summing_to_one_are_refused() -> None:
    with pytest.raises(AssertionError, match="sum to 1"):
        _grammar(weights=(0.3, 0.3, 0.3))


def check_a_hull_of_one_work_is_refused() -> None:
    with pytest.raises(AssertionError, match="two"):
        _grammar(models=("PRAE:921.1", "FD:921.1", "TOCC:921.2"),
                 runs=(BassRun(start=1, bars=1, model="PRAE:921.1"),))


def check_fewer_than_k_models_are_refused() -> None:
    with pytest.raises(AssertionError):
        _grammar(models=("PRAE:921.1", "WTC:851.1"), weights=(0.5, 0.5))


def check_a_slot_outside_the_bar_is_refused() -> None:
    with pytest.raises(AssertionError, match="slots"):
        _grammar(bars=((BassOnset(slot=12, detached=False, move=None),),))


def check_an_undrawn_bar_is_refused() -> None:
    with pytest.raises(AssertionError, match="not drawn"):
        _grammar().bar_unit(2)
    with pytest.raises(AssertionError, match="not drawn"):
        _grammar().bar_unit(0)


def check_runs_must_be_disjoint_hull_models_inside_the_bars() -> None:
    two = ((BassOnset(slot=0, detached=False, move=None),),) * 3
    with pytest.raises(AssertionError, match="disjoint"):
        _grammar(bars=two, runs=(BassRun(start=1, bars=2, model=_HULL[0]), BassRun(start=2, bars=2, model=_HULL[1])))
    with pytest.raises(AssertionError, match="disjoint"):
        _grammar(bars=two, runs=(BassRun(start=2, bars=3, model=_HULL[0]),))
    with pytest.raises(AssertionError, match="not a hull model"):
        _grammar(runs=(BassRun(start=1, bars=1, model="WTC:999.1"),))
    with pytest.raises(AssertionError, match="at least one run"):
        _grammar(runs=())


def check_a_malformed_onset_is_refused() -> None:
    with pytest.raises(AssertionError):
        BassOnset(slot=1, detached=1, move=None)
    with pytest.raises(AssertionError):
        BassOnset(slot=-1, detached=False, move=None)
    with pytest.raises(AssertionError):
        BassOnset(slot=True, detached=False, move=2)


def check_the_committed_artefact_admits_9_8_by_ruling_and_still_refuses_6_8():
    """The operator's floor ruling of 2026-11-25: a 9/8 praeludium draws its bass from the five 9/8 models; 6/8
    (unruled) keeps BWV 850's strike."""
    assert population(metre=(9, 8)) is not None
    assert population(metre=(6, 8)) is None
