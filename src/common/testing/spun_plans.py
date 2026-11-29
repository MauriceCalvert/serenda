"""Compose-free REAL plans of the spun-path Forms, for the tests that check a plan's texture and owner schedule.

`plan_prefix` is compose's plan prefix (`driver.compose`, from `resolve` to `formal_planner.plan`): resolve the
brief, the tension curve, the scoring, the model, the subject pair, no `--bars`, plan -- and stop before the
render. Nothing is written and nothing rendered; the given tracer receives what planning states.

The spun-path Forms are the ones whose model requires a texture preset (`CompositionModel.requires_texture`,
read off `composition_model.MODELS`), and the genres on a Form are read from `data/genres/*.yaml` -- no genre is
ever named here (M010), so a roster change moves the test population without touching a test.

PRIVATE CROSS-MODULE READ: `driver_resolve._resolve_scoring`, compose's own scoring stage, called so the prefix
restates nothing (the census's `tools/research/nvoice_plan_read.py` makes the same read).
"""
import dataclasses
from dataclasses import dataclass
from pathlib import Path

import yaml

from brief.brief_resolver import resolve
from common.constants_taxonomy import SHELVED_PRESETS
from common.domain import FormalPlan, GeneratedSubjectPair, ResolvedBrief, Scoring
from composition_model import MODELS, get_model
from composition_model.base import CompositionModel
from driver_pipeline import _draw_pair
from driver_resolve import _resolve_scoring
from driver_scoring import AFFECTS_DIR, GENRES_DIR, resolve_tension_curve
from planner import formal_planner
from tracer import NULL_TRACER, Tracer

_FORM_KEY: str = "form"


@dataclass(frozen=True)
class SpunPlan:
    """One real plan and the brief and scoring it was planned from."""
    brief: ResolvedBrief
    scoring: Scoring
    plan: FormalPlan


def spun_path_forms() -> list[str]:
    """The Forms that require a texture preset, by name, sorted."""
    forms: list[str] = sorted(name for name, model in MODELS.items() if model.requires_texture)
    assert forms, "no composition model requires a texture; a spun-path plan check has nothing to test"
    return forms


def genres_on(form: str) -> list[str]:
    """Every live roster genre whose `form:` is *form*, read from data/genres/*.yaml, sorted."""
    genres: list[str] = []
    for path in sorted(Path(GENRES_DIR).glob("*.yaml")):
        if path.stem in SHELVED_PRESETS:
            continue
        doc: object = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert isinstance(doc, dict), f"{path}: a genre file is a mapping, got {type(doc).__name__}; fix the file"
        if doc.get(_FORM_KEY) == form:
            genres.append(path.stem)
    assert genres, f"no live roster genre is on the {form!r} Form; a plan check on it has nothing to test"
    return genres


@dataclass(frozen=True)
class DrawnPrefix:
    """compose's prefix up to the plan: the resolved brief (no `--bars`), its scoring, model, tension curve and the
    pair it drew."""
    brief: ResolvedBrief
    scoring: Scoring
    model: CompositionModel
    curve: str
    pair: GeneratedSubjectPair | None


def drawn_prefix(*, genre: str, seed: int, tracer: Tracer = NULL_TRACER, home_key: str | None = None,
                 extra: dict | None = None) -> DrawnPrefix:
    """compose's prefix for *genre* at *seed* up to the plan, with *tracer* wired through the pair draw; *home_key*
    is compose's `--home-key` (None: the seed draws it); *extra* are further brief keys (a conditioned route's
    `development_keys`, `driver_route`)."""
    brief_dict: dict[str, object] = {"genre": genre, "seed": seed, **(extra or {})}
    if home_key is not None:
        brief_dict["home_key"] = home_key
    brief: ResolvedBrief = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief=brief_dict)
    curve: str = resolve_tension_curve(brief_dict=brief_dict, affect=brief.affect)
    scoring: Scoring = _resolve_scoring(brief=brief, humanise_profile=None)[0]
    model: CompositionModel = get_model(brief.composition_model)
    pair: GeneratedSubjectPair | None = _draw_pair(model=model, brief=brief, tracer=tracer)
    return DrawnPrefix(brief=dataclasses.replace(brief, schedule_bars=None), scoring=scoring, model=model,
                       curve=curve, pair=pair)


def plan_prefix(*, genre: str, seed: int, tracer: Tracer = NULL_TRACER, home_key: str | None = None) -> SpunPlan:
    """compose's plan prefix for *genre* at *seed*, with *tracer* wired through the pair draw and the plan."""
    drawn: DrawnPrefix = drawn_prefix(genre=genre, seed=seed, tracer=tracer, home_key=home_key)
    plan: FormalPlan = formal_planner.plan(brief=drawn.brief, pair=drawn.pair, scoring=drawn.scoring,
                                           tension_curve=drawn.curve, tracer=tracer, model=drawn.model)
    return SpunPlan(brief=drawn.brief, scoring=drawn.scoring, plan=plan)


def spun_plans(*, seeds: tuple[int, ...]) -> list[SpunPlan]:
    """The plan of every live genre on every spun-path Form at every seed of *seeds*, Form by Form."""
    assert seeds, "a spun-path plan check needs at least one seed"
    return [plan_prefix(genre=genre, seed=seed)
            for form in spun_path_forms() for genre in genres_on(form) for seed in seeds]
