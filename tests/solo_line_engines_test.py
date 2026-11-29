"""The solo line's LINE ENGINES (`composition_model/solo_line_engines.py`; `docs/Tier3_Design/violin_prelude.md`
S11.7, V1 build step 1).

The `solo_line` Form forwards the hooks that plan and draw a piece to the engine its genre names with
`line_engine:` -- registry dispatch (A001), no default engine (L021). What is asserted: the registry keys
each engine by its own name; the Form forwards every hook, arguments unchanged, to the engine named and
returns its answer; a genre naming no engine, or one the registry lacks, refuses with the legal set, both
at the Form and end to end through the resolver; a resolved brief carries its genre's `line_engine:` and
`walk_grammar:`; the engine a genre names refuses a brief with no walk grammar; and the test fixtures' per-engine
roster read refuses an engine no genre declares. Every refusal ships the input it must reject (E007).

Genres are read off `data/genres/` by their `form:` (M010): no genre is named here.
"""
from __future__ import annotations

import dataclasses
import random
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from brief.brief_resolver import resolve
from common.domain import DramaturgicArc, ResolvedBrief
from composition_model.solo_line import SoloLineModel
from composition_model.solo_line_engines import ENGINES, line_engine
from composition_model.solo_line_passage_engine import PassageEngine
from composition_model.solo_line_slice import slice_dir
from driver_scoring import AFFECTS_DIR, GENRES_DIR, scoring_from_formation
from mix.consort_loader import load_consort_binding
from tests.genre_fixture import engine_genres
from tracer import NullTracer

_HOOKS: tuple[str, ...] = ("pinned_metre", "journey_labels", "body_bars", "plan_spine", "build_spans")
_UNKNOWN: str = "no_such_engine"
_SEED: int = 1000


def _declared(path: Path) -> dict:
    loaded: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    return loaded if isinstance(loaded, dict) else {}


# Every genre file on the Form, by its `form:` -- compound stems included, as `form_field` reads them.
_SOLO_GENRES: list[str] = [
    p.stem for p in sorted(GENRES_DIR.glob("*.yaml")) if _declared(p).get("form") == SoloLineModel.name]


# The genres on the one engine that walks a grammar slice: `walk_grammar:` is the PASSAGE engine's key (the ground_line
# engine plans from `plan_models:` and states none), so the walk-grammar sweeps run on these alone.
_WALK_GENRES: list[str] = [stem for stem, _doc in engine_genres(form=SoloLineModel.name, engine=PassageEngine.name)]


class _Stub:
    """A recording engine: every hook answers with its own name and remembers what it was handed."""

    name: str = "stub_engine"

    def __init__(self) -> None:
        self.calls: list[tuple[str, dict]] = []

    def _answer(self, hook: str, kwargs: dict) -> str:
        self.calls.append((hook, kwargs))
        return f"{hook} answered"

    def pinned_metre(self, **kwargs: object) -> str:
        return self._answer("pinned_metre", kwargs)

    def journey_labels(self, **kwargs: object) -> str:
        return self._answer("journey_labels", kwargs)

    def body_bars(self, **kwargs: object) -> str:
        return self._answer("body_bars", kwargs)

    def plan_spine(self, **kwargs: object) -> str:
        return self._answer("plan_spine", kwargs)

    def build_spans(self, **kwargs: object) -> str:
        return self._answer("build_spans", kwargs)


def _hook_arguments(hook: str) -> dict:
    """Arguments for `hook` naming the stub engine; every value an identity token, so forwarding is exact."""
    merged: dict = {"line_engine": _Stub.name}
    brief: SimpleNamespace = SimpleNamespace(line_engine=_Stub.name)
    token: object = object()
    return {
        "pinned_metre": {"merged": merged, "seed": _SEED, "mode": "major"},
        "journey_labels": {"merged": merged, "mode_key": "major", "tonic": "I", "dominant_label": "V",
                           "answer_interval": 5, "seed": _SEED, "scope": "short"},
        "body_bars": {"brief": brief},
        "plan_spine": {"brief": brief, "pair": token, "body_bars": 22, "jitter_rng": None, "arc": token,
                       "scoring": token, "metre": (3, 4), "templates_path": Path("templates"),
                       "inversion_interval": 7, "cadence_rng": token, "tracer": token},
        "build_spans": {"brief": brief, "pair": token, "scoring": token, "arc": token, "cadences": [],
                        "key_journey": [(1, "C")], "total_bars": 22, "content_rng": token, "tracer": token,
                        "register_frame": None},
    }[hook]


def _resolved(genre: str, **overlay: object) -> ResolvedBrief:
    return resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                   brief={"genre": genre, "seed": _SEED, "home_key": "C", **overlay})


def check_the_roster_puts_a_genre_on_the_form() -> None:
    """CONTROL: the sweeps below are not vacuous."""
    assert _SOLO_GENRES, f"no genre under {GENRES_DIR} is on the {SoloLineModel.name!r} Form"


def check_every_engine_is_registered_under_its_own_name_with_every_hook() -> None:
    assert ENGINES, "the registry holds no engine, so no solo line can plan"
    for name, engine in ENGINES.items():
        assert engine.name == name, f"engine {engine!r} is registered as {name!r}"
        missing: list[str] = [hook for hook in _HOOKS if not callable(getattr(engine, hook, None))]
        assert not missing, f"engine {name!r} lacks the hooks {missing}"


@pytest.mark.parametrize("hook", _HOOKS)
def check_the_form_forwards_each_hook_unchanged_to_the_engine_its_genre_names(
        hook: str, monkeypatch: pytest.MonkeyPatch) -> None:
    stub: _Stub = _Stub()
    monkeypatch.setitem(ENGINES, stub.name, stub)
    arguments: dict = _hook_arguments(hook)
    assert getattr(SoloLineModel(), hook)(**arguments) == f"{hook} answered"
    # A solo line draws no register frame (KB3.6a frames N-voice parts): the Form takes it and forwards the rest.
    forwarded: dict = {k: v for k, v in arguments.items() if k != "register_frame"}
    assert stub.calls == [(hook, forwarded)], f"{hook} reached the engine as {stub.calls}"


@pytest.mark.parametrize("named", [None, "", _UNKNOWN])
def check_a_missing_or_unknown_engine_refuses_naming_the_legal_set(named: object) -> None:
    """REJECT: no name, an empty one and one the registry lacks -- at the registry and at every hook
    kind (a merged-dict hook and a brief hook)."""
    merged: dict = {} if named is None else {"line_engine": named}
    for attempt in (lambda: line_engine(name=named),
                    lambda: SoloLineModel().pinned_metre(merged=merged, seed=_SEED, mode="major"),
                    lambda: SoloLineModel().body_bars(brief=SimpleNamespace(line_engine=named))):
        with pytest.raises(AssertionError, match="line_engine:") as refused:
            attempt()
        assert all(repr(name) in str(refused.value) for name in ENGINES), str(refused.value)


@pytest.mark.parametrize("genre", _SOLO_GENRES)
def check_every_genre_on_the_form_names_a_registered_engine(genre: str) -> None:
    declared: dict = _declared(GENRES_DIR / f"{genre}.yaml")
    assert declared.get("line_engine") in ENGINES, (
        f"{genre}.yaml names line_engine {declared.get('line_engine')!r}; the registry holds {sorted(ENGINES)}")


def check_the_walk_grammar_sweeps_are_not_vacuous() -> None:
    """CONTROL: some genre walks a grammar slice, and each names one that exists on disk."""
    assert _WALK_GENRES, "no genre names the passage engine"
    for genre in _WALK_GENRES:
        slice_dir(slice_name=_declared(GENRES_DIR / f"{genre}.yaml").get("walk_grammar"))


@pytest.mark.parametrize("genre", _SOLO_GENRES)
def check_a_resolved_brief_carries_its_genres_engine(genre: str) -> None:
    assert _resolved(genre).line_engine == _declared(GENRES_DIR / f"{genre}.yaml")["line_engine"]


@pytest.mark.parametrize("genre", _WALK_GENRES)
def check_a_resolved_brief_carries_its_genres_engine_and_walk_grammar(genre: str) -> None:
    declared: dict = _declared(GENRES_DIR / f"{genre}.yaml")
    brief: ResolvedBrief = _resolved(genre)
    assert (brief.line_engine, brief.walk_grammar) == (declared["line_engine"], declared["walk_grammar"])


@pytest.mark.parametrize("genre", _SOLO_GENRES)
def check_a_brief_naming_an_unknown_engine_refuses_at_resolve(genre: str) -> None:
    """REJECT, end to end: the Form pins the metre at resolve time, so the dispatch refuses there."""
    with pytest.raises(AssertionError, match=_UNKNOWN):
        _resolved(genre, line_engine=_UNKNOWN)


@pytest.mark.parametrize("genre", _WALK_GENRES)
def check_a_walk_grammar_that_is_a_path_refuses_at_resolve(genre: str) -> None:
    """REJECT: `walk_grammar:` becomes a path component, so it is ONE folder name (brief_slice)."""
    with pytest.raises(AssertionError, match="walk_grammar"):
        _resolved(genre, walk_grammar=f"../{_declared(GENRES_DIR / f'{genre}.yaml')['walk_grammar']}")


@pytest.mark.parametrize("genre", _WALK_GENRES)
def check_the_engine_refuses_a_brief_with_no_walk_grammar(genre: str) -> None:
    """REJECT, at the engine the genre names, a brief whose walk grammar is gone (L021: no default slice); the
    brief as resolved carries the genre's own (`check_a_resolved_brief_carries_its_genres_engine_and_walk_grammar`)."""
    brief: ResolvedBrief = _resolved(genre)
    scoring = scoring_from_formation(load_consort_binding(brief.consort, voice_count=brief.voice_count))
    bars: int = SoloLineModel().body_bars(brief=brief)
    with pytest.raises(AssertionError, match="walk_grammar:"):
        SoloLineModel().plan_spine(
            brief=dataclasses.replace(brief, walk_grammar=""), pair=None, body_bars=bars, jitter_rng=None,
            arc=DramaturgicArc(climax_bar=1, tension_curve=[0.0] * bars, register_apex={}), scoring=scoring,
            metre=tuple(brief.metre), templates_path=Path(), inversion_interval=0, cadence_rng=random.Random(_SEED),
            tracer=NullTracer())


def check_the_fixtures_read_one_engines_genres_and_refuse_an_engine_none_declares() -> None:
    """The harness's per-engine roster read (`genre_fixture.engine_genres`) gives exactly the Form's genres that
    name each engine, and refuses an engine no genre declares."""
    for engine in {_declared(GENRES_DIR / f"{g}.yaml")["line_engine"] for g in _SOLO_GENRES}:
        assert [stem for stem, _doc in engine_genres(form=SoloLineModel.name, engine=engine)] == [
            g for g in _SOLO_GENRES if _declared(GENRES_DIR / f"{g}.yaml")["line_engine"] == engine]
    with pytest.raises(AssertionError, match=_UNKNOWN):
        engine_genres(form=SoloLineModel.name, engine=_UNKNOWN)
