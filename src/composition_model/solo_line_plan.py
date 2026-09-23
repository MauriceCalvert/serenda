"""The solo line's MODEL FILES, and the grid the walk carries.

The genre names the directory of model files with `plan_models:` (M010: the code never names a genre),
and this module lists them (`model_files`, `model_metre`); `solo_line_plan_parts` reads each part of a
file. On the compose path no model is drawn or followed: R10 retired ruling R4
(`docs/Tier3_Design/cello_prelude_rules_layer.md` S12.1), the plan is the rules'
(`solo_line_rules_draw.composed_plan`), and a model file supplies only the surface tables of the piece's
own metre (`solo_line_rules_draw._surface`). `drawn_model` and `model_plan` are R4's draw -- ONE Bach
piece's whole architecture in a new key (`docs/Tier3_Design/cello_prelude.md` S8.2) -- and only tests
call them. `plan_spans` and `walk_grid` belong to the walk chain and read their plan as a `WalkPlan`, so
any plan type the walk reads builds a grid. The render reads the plan off `FormalPlan.model_plan` and
draws nothing (A005).
"""
from __future__ import annotations

import os
import random

import yaml

from common.domain import CadenceSpec, FigurationSpec, HarmonicGrid, ModelPlan, PlanRegion, WalkPlan
from composition_model import solo_line_plan_parts as part
from composition_model.solo_line_bass_grammar import model_bass, model_clock
from composition_model.solo_line_top_grammar import model_top
from composition_model.solo_line_weave_grammar import model_weave
from composition_model.solo_line_figure import model_figure
from composition_model.solo_line_slice import slice_dir
from composition_model.solo_line_walk_anchors import NUMERALS, bar_keys
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_journey_resolver import resolve_journey
from theory.harmony_scale import parse_key
from tracer import NULL_TRACER, Tracer

_MODEL_RNG_SALT = 8101          # the model draw's own stream, so every hook that asks draws the same one
SOLO_VOICE = 0                  # the one voice a solo line writes
_PITCH_CLASSES = 12


def model_files(*, slice_name: str) -> tuple[dict, ...]:
    """Every model file in `data/models/<slice_name>/`, in filename order.

    The directory is named by the genre file, so this module never names a genre (M010)."""
    root = slice_dir(kind="models", slice_name=slice_name)
    names = sorted(n for n in os.listdir(root) if n.endswith(".yaml") and not n.startswith("_"))
    assert names, (f"{root} holds no model file; the weave engine reads its surface tables from the "
                   f"model file in the piece's own metre (cello_prelude_rules_layer.md S6.4)")
    found = []
    for name in names:
        with open(os.path.join(root, name), encoding="utf-8") as handle:
            raw = yaml.safe_load(handle)
        part.need(raw, "identity", dict, f"model file {name}")
        found.append(raw)
    return tuple(found)


def drawn_model(*, slice_name: str, seed: int, mode: str) -> dict:
    """ONE model per piece (ruling R4), drawn among the models of the piece's mode.

    Ruling R5 leaves only major models for now, so a minor piece finds none and refuses."""
    fitting = [m for m in model_files(slice_name=slice_name) if _mode(model=m) == mode]
    assert fitting, (
        f"data/models/{slice_name} holds no {mode} model; ruling R5 builds the major models first "
        f"(the 1008 minor model waits for an ear pass), so compose this Form in a major key")
    return fitting[random.Random(seed + _MODEL_RNG_SALT).randrange(len(fitting))]


def model_bars(*, model: dict) -> int:
    """The model piece's own bar count -- the length a composition following it takes (R4)."""
    bars = part.need(model["identity"], "bars", int, _where(model=model))
    assert bars > 0, f"{_where(model=model)}: `identity.bars` must be positive, got {bars}"
    return bars


def model_metre(*, model: dict) -> tuple[int, int]:
    """The model piece's metre, which the composition takes (the tiles are its beats, S8.4)."""
    return part.metre(part.need(model["identity"], "metre", str, _where(model=model)), _where(model=model))


def model_labels(*, model: dict) -> list[str]:
    """The key itinerary as degrees of home (`I V ii I`), in order: the piece's key journey."""
    where = _where(model=model)
    return [part.need(r, "degree", str, where) for r in part.rows(model, "key_itinerary", where)]


def model_plan(
    *, model: dict, home_key: str, key_path: list[str], metre: tuple[int, int],
) -> ModelPlan:
    """The drawn model's architecture in the drawn key (S8.10). The brief's key path and metre must
    BE the model's itinerary and metre -- the resolver took them from it -- so any disagreement is a
    route around the model (a brief `key_journey`, a pinned metre) and refuses."""
    where = _where(model=model)
    model_tonic, _ = part.tonic(part.need(model["identity"], "home_key", str, where), where)
    home_tonic, home_mode = parse_key(home_key)
    assert _mode(model=model) == home_mode, f"{where} is not a {home_mode} model, so it cannot be in {home_key}"
    transpose = (home_tonic - model_tonic) % _PITCH_CLASSES  # lawcheck: L028 pitch-class fold
    assert resolve_journey(home_key=home_key, journey=model_labels(model=model)) == list(key_path), (
        f"{where}: the key path {key_path} is not the model's itinerary {model_labels(model=model)} in "
        f"{home_key}; a solo line follows its model's keys, so a brief key_journey cannot steer it")
    assert tuple(metre) == model_metre(model=model), (
        f"{where}: the piece is in {metre} but the model is in {model_metre(model=model)}")
    pedals = part.pedals(model, transpose, where)
    block, tile_end = part.block(model, pedals, where)
    return ModelPlan(
        model=where, metre=tuple(metre), bars=model_bars(model=model), home_key=home_key,
        arch=part.arch(model, where), phases=part.phases(model, where),
        regions=_regions(model=model, key_path=key_path), pedals=pedals, block=block,
        block_tile_end=tile_end, apex=part.apex(model, where), close=part.close(model, where),
        devices=part.devices(model, where), phase_degrees=_phase_degrees(model=model),
        bass=model_bass(model=model, where=where), top=model_top(model=model, where=where),
        clock=model_clock(model=model, where=where),
        figure=model_figure(model=model, where=where),
        weave=model_weave(model=model, where=where))


def plan_spans(*, plan: WalkPlan) -> tuple[tuple[int, int, str, str], ...]:
    """The figuration spans as `(first bar, last bar, key, phase)`: one per phase, split where a key
    region begins inside it, because a span's key is constant (FigurationSpec.from_key). Each span's key is
    its first bar's region's, read off the one bar -> region lookup (`bar_keys`, A007)."""
    starts = sorted(r.first_bar for r in plan.regions)
    _keys, regions = bar_keys(plan=plan)
    out: list[tuple[int, int, str, str]] = []
    for phase in plan.phases:
        cuts = [phase.first_bar] + [b for b in starts if phase.first_bar < b <= phase.last_bar]
        for first, following in zip(cuts, cuts[1:] + [phase.last_bar + 1]):
            out.append((first, following - 1, plan.regions[regions[first - 1]].key, phase.name))
    return tuple(out)


def walk_grid(
    *, plan: WalkPlan, walk: tuple[int, ...], secondaries: dict[int, tuple[str, str]],
    key_journey: list[tuple[int, str]], cadences: list[CadenceSpec], tracer: Tracer = NULL_TRACER,
) -> tuple[list[FigurationSpec], HarmonicGrid]:
    """The figuration spans carrying the walk -- one per `plan_spans` span, as degrees of its own key --
    and the harmonic grid they build with the applied dominants (S8.11, S8.12)."""
    figurations = [FigurationSpec(start_bar=first, bars=last - first + 1, from_key=key, lead_voice=SOLO_VOICE,
                                  progression=walk[first - 1:last]) for first, last, key, _phase in plan_spans(plan=plan)]
    return figurations, plan_harmonic_grid(
        key_journey=key_journey, cadences=cadences, entries=[], episodes=[], total_bars=plan.bars,
        metre=plan.metre, figurations=figurations, tracer=tracer, secondaries=secondaries)


def _regions(*, model: dict, key_path: list[str]) -> tuple[PlanRegion, ...]:
    where = _where(model=model)
    found = part.rows(model, "key_itinerary", where)
    return tuple(
        PlanRegion(degree=part.need(r, "degree", str, where), key=key,
                   first_bar=part.need(r, "first_bar", int, where),
                   last_bar=part.need(r, "last_bar", int, where),
                   entry=tuple(str(e) for e in part.need(r, "entry", list, where)))
        for r, key in zip(found, key_path, strict=True))


def _phase_degrees(*, model: dict) -> tuple[tuple[str, tuple[str, ...]], ...]:
    """Per arch type the model lists, the degrees its own span of that type uses (their shares are the
    promoted evidence; the walk reads only which degrees appear)."""
    where = _where(model=model)
    block = part.need(model, "phase_degrees", dict, where)
    found = []
    for name in sorted(k for k in block if k != "sources"):
        shares = part.need(block, name, dict, where)
        assert shares and set(shares) <= set(NUMERALS), (
            f"{where}: phase_degrees.{name} must name degrees among {NUMERALS}, got {sorted(shares)}")
        found.append((name, tuple(sorted(shares))))
    return tuple(found)


def _mode(*, model: dict) -> str:
    """The model's mode, read from its key and held to its `home_mode` field."""
    where = _where(model=model)
    _, mode = part.tonic(part.need(model["identity"], "home_key", str, where), where)
    assert part.need(model["identity"], "home_mode", str, where) == mode, (
        f"{where}: home_mode disagrees with home_key")
    return mode


def _where(*, model: dict) -> str:
    return str(part.need(model, "model", str, "a model file"))
