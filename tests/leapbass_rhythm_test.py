"""The praeludium's drawn bass (design_c3.md S6.4, S12): `planner.leapbass_rhythm` and `common.domain_leapbass`.

Every check runs on a SYNTHETIC artefact written to tmp_path (E008: no golden output) -- the hull, the floor,
the streams and the loader's refusals are properties of the draw, not of Bach's numbers.
"""
import json
from dataclasses import replace
from pathlib import Path

import pytest

from common.constants_figuration import FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_LEAPBASS
from common.constants_planner_axes import (
    AXIS_SALTS, HULL_BLEND_K, HULL_MAX_WEIGHT, HULL_MIN_POPULATION, SEED_AXIS_LEAPBASS_BAR_SALT,
    SEED_AXIS_LEAPBASS_HULL_SALT,
)
from common.domain import FigurationSpec
from common.domain_leapbass import BassOnset, LeapBassGrammar
from planner.leapbass_rhythm import draw_leapbass, population, stamp_leapbass_grammar
from planner.leapbass_table import load_leapbass_table

_STAMP: dict = {"schema": "canonical", "db_label": "canonical.db", "derivations": ["load@2.0.0@2026-09-21"]}


def _units(model: int, metre_slots: int) -> list:
    """Model *model*'s units: each a distinct strike pattern, so a drawn unit names its model."""
    return [[[0, False, None], [metre_slots // 2, model % 2 == 0, model]], [[4, True, -model]], []]


def _artefact(*, n34: int = HULL_MIN_POPULATION, n68: int = HULL_MIN_POPULATION - 7, works: int | None = None,
              floor_exceptions: dict | None = None) -> dict:
    """*n34* 3/4 models and *n68* 6/8 models; *works* distinct works among the 3/4 ones (default: all)."""
    models: dict = {}
    for i in range(n34):
        work = 900 + (i if works is None else i % works)
        models[f"PRAE:{work}.{i + 1}"] = {"group": "PRAE", "metre": [3, 4], "units": {"3/4": _units(i + 1, 12)}}
    for i in range(n68):
        models[f"WTC:{850 + i}.1"] = {"group": "WTC", "metre": [6, 8], "units": {"6/8": _units(i + 1, 12)}}
    return {"meta": {"corpus": _STAMP, "groups": {}, "census": {}},
            "floor_exceptions": floor_exceptions or {}, "models": models}


def _write(tmp_path: Path, raw: dict, *, text: str | None = None) -> Path:
    path = tmp_path / "leapbass_bar_rhythm.yaml"
    path.write_text(json.dumps(raw) if text is None else text, encoding="utf-8")
    return path


def _span(start: int, family: str) -> FigurationSpec:
    return FigurationSpec(start_bar=start, bars=4, from_key="C", progression=(1, 4, 5, 1), figure_family=family)


# ---- the streams and the hull ----------------------------------------------

def check_the_two_salts_are_axis_salts_and_distinct() -> None:
    assert SEED_AXIS_LEAPBASS_HULL_SALT in AXIS_SALTS and SEED_AXIS_LEAPBASS_BAR_SALT in AXIS_SALTS
    assert len(set(AXIS_SALTS)) == len(AXIS_SALTS)


def check_the_same_seed_draws_the_same_bars(tmp_path: Path) -> None:
    path = _write(tmp_path, _artefact())
    first = draw_leapbass(seed=11, metre=(3, 4), total_bars=24, path=path)
    assert first == draw_leapbass(seed=11, metre=(3, 4), total_bars=24, path=path)
    assert first != draw_leapbass(seed=12, metre=(3, 4), total_bars=24, path=path)


def check_the_hull_is_k_models_spanning_two_works(tmp_path: Path) -> None:
    """14 of 16 models share one work: every hull still spans two."""
    raw = _artefact()
    names = sorted(raw["models"])
    for name in names[:14]:
        model = raw["models"].pop(name)
        raw["models"][f"PRAE:999.{name.split('.')[1]}"] = model
    path = _write(tmp_path, raw)
    for seed in range(200):
        grammar = draw_leapbass(seed=seed, metre=(3, 4), total_bars=4, path=path)
        assert len(grammar.models) == HULL_BLEND_K
        assert len({m.split(":")[1].split(".")[0] for m in grammar.models}) >= 2, grammar.models
        assert max(grammar.weights) <= HULL_MAX_WEIGHT


def check_a_later_bar_never_shifts_an_earlier_one(tmp_path: Path) -> None:
    """One sequential bar stream: a draw over N bars is the first N bars of a draw over N + 5."""
    path = _write(tmp_path, _artefact())
    for seed in range(50):
        short = draw_leapbass(seed=seed, metre=(3, 4), total_bars=9, path=path)
        long = draw_leapbass(seed=seed, metre=(3, 4), total_bars=14, path=path)
        assert short.bars == long.bars[:9] and short.models == long.models and short.weights == long.weights


def check_a_drawn_unit_is_one_of_the_hull_models(tmp_path: Path) -> None:
    path = _write(tmp_path, _artefact())
    grammar = draw_leapbass(seed=3, metre=(3, 4), total_bars=30, path=path)
    hull = {int(m.split(".")[1]) for m in grammar.models}
    for bar in range(1, 31):
        unit = grammar.bar_unit(bar)
        moves = {abs(o.move) for o in unit if o.move is not None}
        assert moves <= hull, (bar, unit, grammar.models)


# ---- the floor (S6.2 Q1) ---------------------------------------------------

def check_a_metre_under_the_floor_draws_nothing(tmp_path: Path) -> None:
    path = _write(tmp_path, _artefact())
    assert population(metre=(6, 8), path=path) is None
    assert draw_leapbass(seed=1, metre=(6, 8), total_bars=8, path=path) is None
    assert population(metre=(2, 4), path=path) is None          # no model at all


def check_a_floor_exception_admits_the_metre(tmp_path: Path) -> None:
    path = _write(tmp_path, _artefact(floor_exceptions={"6/8": "operator-ruling-test"}))
    assert len(population(metre=(6, 8), path=path)) == HULL_MIN_POPULATION - 7
    assert draw_leapbass(seed=1, metre=(6, 8), total_bars=8, path=path) is not None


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


def check_every_leaping_bass_span_carries_the_draw(tmp_path: Path) -> None:
    path = _write(tmp_path, _artefact())
    spans = [_span(1, FIGURE_FAMILY_LEAPBASS), _span(5, FIGURE_FAMILY_DIALOGUE), _span(9, FIGURE_FAMILY_LEAPBASS)]
    out = stamp_leapbass_grammar(spans=spans, seed=5, metre=(3, 4), total_bars=12, path=path)
    want = draw_leapbass(seed=5, metre=(3, 4), total_bars=12, path=path)
    assert out[0].leapbass_grammar == want and out[2].leapbass_grammar == want
    assert out[1] == spans[1] and out[1].leapbass_grammar is None


def check_a_floor_refused_metre_stamps_nothing(tmp_path: Path) -> None:
    path = _write(tmp_path, _artefact())
    spans = [_span(1, FIGURE_FAMILY_LEAPBASS)]
    assert stamp_leapbass_grammar(spans=spans, seed=5, metre=(6, 8), total_bars=4, path=path) is spans


# ---- the grammar's own refusals --------------------------------------------

def _grammar(**over: object) -> LeapBassGrammar:
    base = dict(models=("PRAE:921.1", "PRAE:922.1", "WTC:851.1"), weights=(0.3, 0.3, 0.4),
                bars=((BassOnset(slot=0, detached=False, move=None),),), bar_slots=12)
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
        _grammar(models=("PRAE:921.1", "FD:921.1", "TOCC:921.2"))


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


def check_a_malformed_onset_is_refused() -> None:
    with pytest.raises(AssertionError):
        BassOnset(slot=1, detached=1, move=None)
    with pytest.raises(AssertionError):
        BassOnset(slot=-1, detached=False, move=None)
    with pytest.raises(AssertionError):
        BassOnset(slot=True, detached=False, move=2)


# ---- the loader's refusals (external data) ---------------------------------

def check_the_loader_reads_a_valid_artefact(tmp_path: Path) -> None:
    table = load_leapbass_table(path=_write(tmp_path, _artefact()))
    assert [n for n, _u in table.models] == sorted(n for n, _u in table.models)


@pytest.mark.parametrize("break_it", [
    lambda raw: raw.pop("floor_exceptions"),
    lambda raw: raw.update(extra=1),
    lambda raw: raw["meta"].pop("corpus"),
    lambda raw: raw["meta"]["corpus"].update(derivations=[]),
    lambda raw: raw.update(models={}),
    lambda raw: raw["models"].update({"no-colon": raw["models"]["PRAE:900.1"]}),
    lambda raw: raw["models"]["PRAE:900.1"].update(group="WTC"),
    lambda raw: raw["models"]["PRAE:900.1"]["units"].update({"3/4": [[[0, False]]]}),
    lambda raw: raw["models"]["PRAE:900.1"]["units"].update({"3/4": [[[12, False, None]]]}),
    lambda raw: raw["models"]["PRAE:900.1"]["units"].update({"3/4": [[[4, False, None], [0, False, None]]]}),
    lambda raw: raw["models"]["PRAE:900.1"]["units"].update({"3/4": [[[0, "yes", None]]]}),
    lambda raw: raw["models"]["PRAE:900.1"]["units"].update({"3/4": []}),
    lambda raw: raw["models"]["PRAE:900.1"]["units"].update({"three": [[]]}),
    lambda raw: raw.update(floor_exceptions={"6/8": ""}),
])
def check_a_malformed_artefact_is_refused(tmp_path: Path, break_it: object) -> None:
    raw = _artefact()
    break_it(raw)
    with pytest.raises(AssertionError):
        load_leapbass_table(path=_write(tmp_path, raw))


def check_a_duplicate_model_key_is_refused(tmp_path: Path) -> None:
    raw = _artefact(n34=1, n68=0)
    text = json.dumps(raw)
    model = json.dumps(raw["models"]["PRAE:900.1"])
    doubled = text.replace(f'"PRAE:900.1": {model}', f'"PRAE:900.1": {model}, "PRAE:900.1": {model}')
    assert doubled != text
    with pytest.raises(AssertionError, match="duplicate"):
        load_leapbass_table(path=_write(tmp_path, raw, text=doubled))


def check_a_missing_artefact_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="Mine it"):
        load_leapbass_table(path=tmp_path / "absent.yaml")


def check_the_grammar_rides_the_span_beside_the_peer() -> None:
    span = replace(_span(1, FIGURE_FAMILY_LEAPBASS), leapbass_grammar=_grammar())
    assert span.leapbass_grammar.bar_unit(1)[0].slot == 0 and span.peer_grammar is None
