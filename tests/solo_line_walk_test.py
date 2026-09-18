"""The solo line's harmonic walk (S3a, `docs/Tier3_Design/cello_prelude.md` S8.11): what every draw keeps,
where the draws vary, what the walk refuses, and the S3a gate.

A walk is Bach's grammar conditioned on the drawn model's architecture. Every draw must keep every rule
(each is proved Bach's by tests/analysis/cello_prelude_walk_rules_test.py), the model's devices must sound
at their bars as link classes, and the roots inside a device must still VARY between draws where the
anchors leave room -- the devices are never Bach's roots copied. The gate: over 200 draws per model, the
share of each link class and of each degree sits inside Bach's own share for that model, widened to two
standard errors at his own count (a Wilson interval, so a share of 0 keeps a band). Every refusal ships the
input it must reject (E007).
"""
from __future__ import annotations

import copy
import functools
import math
import random
from dataclasses import replace
from pathlib import Path

import pytest
import yaml

from common.domain import PlanDevice
from composition_model.solo_line_plan import model_files, model_labels, model_metre, model_plan
from composition_model.solo_line_walk import State, backward, draw_walk, step, walk_roots
from composition_model.solo_line_walk_grammar import WalkGrammar, load_walk_grammar
from composition_model.solo_line_walk_rules import HOLD, NUMERALS, bar_rules, token
from planner.key_journey_resolver import resolve_journey
from theory.root_motion import link_class

_MODELS = "cello_prelude"
_DRAWS = 200
_Z = 2.0
_GRAMMAR = Path(__file__).resolve().parents[1] / "data" / "grammars" / "cello_prelude" / "walk_free.yaml"
_CASES = (("1007", "C"), ("1009", "F"))


def _plan(bwv: str, home_key: str):
    model = copy.deepcopy(next(m for m in model_files(slice_name=_MODELS) if m["identity"]["bwv"] == bwv))
    return model_plan(model=model, home_key=home_key, key_path=resolve_journey(home_key, model_labels(model=model)),
                      metre=model_metre(model=model))


@functools.lru_cache(maxsize=None)
def _draws(bwv: str, home_key: str) -> tuple[object, tuple, tuple[tuple[int, ...], ...]]:
    """The plan, its bar rules, and `_DRAWS` walks as roots -- one backward pass, many forward draws."""
    plan = _plan(bwv, home_key)
    rules = bar_rules(plan=plan)
    grammar = load_walk_grammar()
    beta = backward(rules=rules, grammar=grammar)
    walks = tuple(tuple(walk_roots(rules=rules, grammar=grammar, beta=beta, rng=random.Random(seed)))
                  for seed in range(_DRAWS))
    return plan, rules, walks


def _wilson(count: int, n: int) -> tuple[float, float]:
    share = count / n
    centre = (share + _Z * _Z / (2 * n)) / (1 + _Z * _Z / n)
    half = _Z * math.sqrt(share * (1 - share) / n + _Z * _Z / (4 * n * n)) / (1 + _Z * _Z / n)
    return centre - half, centre + half


def _bach(bwv: str) -> dict:
    """Bach's own downbeat counts for one model, each promoted entry read at its `value`."""
    block = yaml.safe_load(_GRAMMAR.read_text(encoding="utf-8"))["downbeats"][f"BWV {bwv}"]
    return {key: block[key]["value"] for key in ("bars", "degree_counts", "links", "link_counts")}


@pytest.mark.parametrize("bwv, home_key", _CASES)
def check_every_draw_keeps_every_rule(bwv: str, home_key: str) -> None:
    """Each draw is walked through the walk's own `step`: every move allowed, every weight positive, every
    region closed on a V->I it has heard."""
    _plan_, rules, walks = _draws(bwv, home_key)
    grammar = load_walk_grammar()
    for walk in walks:
        state: State = (walk[0], False, None, 0)
        assert walk[0] in rules[0].roots
        for bar in range(len(rules) - 1):
            stepped = step(rule=rules[bar], following=rules[bar + 1], grammar=grammar, state=state, root=walk[bar + 1])
            assert stepped is not None and stepped[0] > 0, f"bar line {bar + 1}|{bar + 2} broke a rule"
            state = stepped[1]
            assert state[1] or not rules[bar + 1].closes


@pytest.mark.parametrize("bwv, home_key", _CASES)
def check_the_devices_sound_at_their_bars_as_link_classes(bwv: str, home_key: str) -> None:
    plan, rules, walks = _draws(bwv, home_key)
    for walk in walks:
        for device in plan.devices:
            for n, (here, there) in enumerate(zip(device.positions, device.positions[1:])):
                assert len({walk[b - 1] for b in range(here, there)}) == 1, "a device holds between its chords"
                moved = link_class(root_a=walk[there - 2], key_a=rules[there - 2].key, root_b=walk[there - 1],
                                   key_b=rules[there - 1].key)
                assert moved == device.link_class(n), f"{device.kind} at {here}->{there} moved {moved}"


def check_the_roots_inside_a_device_vary_where_the_anchors_leave_room() -> None:
    """1009's long chain over the dominant pedal starts wherever the apex bar's chord still holds the apex:
    the class is the model's, the roots are drawn."""
    plan, _rules, walks = _draws("1009", "F")
    chain = next(d for d in plan.devices if d.kind == "chain" and d.first_bar == 47)
    assert len({walk[chain.first_bar - 1] for walk in walks}) > 1


@pytest.mark.parametrize("bwv, home_key", _CASES)
def check_the_walk_is_seeded_and_varies_between_seeds(bwv: str, home_key: str) -> None:
    plan = _plan(bwv, home_key)
    grammar = load_walk_grammar()
    once = draw_walk(plan=plan, grammar=grammar, rng=random.Random(7))
    assert draw_walk(plan=plan, grammar=grammar, rng=random.Random(7)) == once
    _plan_, _rules, walks = _draws(bwv, home_key)
    assert len(set(walks)) > _DRAWS // 2, "the free bars must be drawn, not fixed"


@pytest.mark.parametrize("bwv, home_key", _CASES)
def check_the_walk_sits_inside_bachs_bands(bwv: str, home_key: str) -> None:
    """THE S3a GATE: link classes and degrees against Bach's own downbeat grid for this model."""
    _plan_, rules, walks = _draws(bwv, home_key)
    bach = _bach(bwv)
    links: dict[str, int] = {}
    degrees: dict[str, int] = {}
    for walk in walks:
        for rule, root in zip(rules, walk):
            name = token(root=root, key=rule.key)
            degrees[name] = degrees.get(name, 0) + 1
        distinct = [(r, rules[i].key) for i, r in enumerate(walk) if i == 0 or walk[i - 1] != r]
        for (a, ka), (b, kb) in zip(distinct, distinct[1:]):
            cls = link_class(root_a=a, key_a=ka, root_b=b, key_b=kb)
            links[cls] = links.get(cls, 0) + 1
    for observed, counts, n in ((links, bach["link_counts"], bach["links"]),
                                (degrees, bach["degree_counts"], bach["bars"])):
        total = sum(observed.values())
        for name in set(observed) | set(counts):
            low, high = _wilson(counts.get(name, 0), n)
            share = observed.get(name, 0) / total
            assert low <= share <= high, (
                f"BWV {bwv}: {name} is {share:.3f} of the walk's, outside Bach's band [{low:.3f}, {high:.3f}] "
                f"({counts.get(name, 0)} of {n})")


# --- refusals: each ships the input it must reject ---------------------------------------------


def check_anchors_that_disagree_refuse() -> None:
    """Bar 1 inside a static pedal: the tonic and V cannot both open the piece."""
    plan = _plan("1007", "C")
    pedals = list(plan.pedals)
    pedals[0] = replace(pedals[0], changes_harmony=False)
    with pytest.raises(AssertionError, match="admits no root"):
        bar_rules(plan=replace(plan, pedals=tuple(pedals)))


def check_a_device_forced_against_a_static_hold_refuses() -> None:
    """A chain crossing a static pedal would have to move where the pedal holds."""
    plan = _plan("1007", "C")
    chain = PlanDevice(kind="chain", classes=("falling_fifth",), first_bar=31, last_bar=34, positions=(31, 32, 33, 34))
    with pytest.raises(AssertionError, match="is forced to"):
        bar_rules(plan=replace(plan, devices=tuple(sorted(plan.devices + (chain,), key=lambda d: d.first_bar))))


def check_a_line_both_forced_and_refused_refuses() -> None:
    """A sequence ending where a chain begins with its own class forces what the chain refuses."""
    plan = _plan("1007", "C")
    run = PlanDevice(kind="sequence", classes=("falling_fifth", "rising_step"), first_bar=23, last_bar=26,
                     positions=(23, 24, 25, 26))
    chain = PlanDevice(kind="chain", classes=("falling_fifth",), first_bar=26, last_bar=29, positions=(26, 27, 28, 29))
    devices = tuple(sorted(plan.devices + (run, chain), key=lambda d: d.first_bar))
    with pytest.raises(AssertionError, match="which a device refuses there"):
        bar_rules(plan=replace(plan, devices=devices))


def check_a_grammar_that_cannot_close_a_region_refuses() -> None:
    """Take V -> I out of the major grammar and no region can close on its cadence."""
    grammar = load_walk_grammar()
    major = {d: dict(row) for d, row in grammar.moves["major"].items()}
    major["V"] = {"II": 1}
    crippled = WalkGrammar(moves={**grammar.moves, "major": major},
                           leaves={**grammar.leaves, "major": {**grammar.leaves["major"], "V": 1}}, holds=grammar.holds)
    with pytest.raises(AssertionError, match="no walk honours every anchor"):
        draw_walk(plan=_plan("1007", "C"), grammar=crippled, rng=random.Random(1))


def check_a_forced_hold_is_never_a_move() -> None:
    """The walk's own step refuses a move across a static-pedal bar line."""
    plan = _plan("1007", "C")
    rules = bar_rules(plan=plan)
    line = next(i for i, r in enumerate(rules) if r.link == HOLD)
    here = rules[line].roots[0]
    other = next(r for r in rules[line + 1].roots + tuple(range(12)) if r != here)
    assert step(rule=rules[line], following=rules[line + 1], grammar=load_walk_grammar(),
                state=(here, True, None, 0), root=other) is None
    assert NUMERALS[4] == token(root=here, key=rules[line].key), "a static pedal holds V"
