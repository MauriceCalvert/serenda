"""The solo line's harmonic walk (S3a, `docs/Tier3_Design/cello_prelude.md` S8.11) on the plans the passage engine's
FRAME places: what every draw keeps, where the draws vary, what the walk refuses, and how it numbers a degree.

The walk chain is every solo line's (`docs/Tier3_Design/cello_prelude_passage.md` S5.1), so the frame's plans exercise
it: every gate placement of every genre on the passage engine (the harness, `tests/solo_line_frame_fixtures.py`),
walked under the frame's own conditioning (`admits`, `guarded`) as the engine walks it. Every draw keeps every rule
(each read off Bach's hand grids, S8.11), a seed repeats its walk, and the draws vary. How MANY walks a plan admits is
the frame census's, exact per placement (`solo_line_frame_census_test`): the stronger guard of the chain.

Retired with the model-file plans (`cello_prelude_passage.md` S7.10, A's D-A6): the S3a gate, which held one model
plan's link and degree shares to Bach's downbeat grid for that one piece (the grid left `walk_free.yaml` with it), and
the checks that a model's devices sound at its bars. No product plan carries a model's architecture.

Every refusal ships the input it must reject (E007), built on a gate plan's own architecture with nothing conditioned:
its arrival or its dominant block made a STATIC pedal, a device laid over it, or a grammar that cannot close a region.
"""
from __future__ import annotations

import functools
import random
from dataclasses import replace

import pytest

from common.domain import FrameWalkView, PlanDevice
from composition_model.solo_line_walk import draw_walk, start_state, step, walk_roots
from composition_model.solo_line_walk_anchors import CLOSE_ARCH, natural_scale
from composition_model.solo_line_walk_grammar import WalkGrammar
from composition_model.solo_line_walk_rules import HOLD, NUMERALS, BarRule, bar_rules, token
from tests.solo_line_frame_fixtures import (DRAWS, GENRES, PassageGenre, each_placement, gate_plans, grammar,
                                            plan_rules)
from theory.harmony_scale import parse_key

_GENRE = GENRES[0]          # the refusals are built on one genre's first gate plan: the chain they test is every genre's
_CHORDS = 4                 # the chords of each device a refusal lays over the plan


@functools.lru_cache(maxsize=None)
def _draws(genre: PassageGenre, index: int) -> tuple[FrameWalkView, tuple[BarRule, ...], tuple[tuple[int, ...], ...]]:
    """A gate plan's walk view, its bar rules under its own conditioning, and `DRAWS` walks as roots -- one backward
    pass, many forward draws."""
    plan = gate_plans(genre)[index]
    rules, beta = plan_rules(genre, plan)
    walks = tuple(tuple(walk_roots(rules=rules, grammar=grammar(genre), beta=beta, rng=random.Random(seed)))
                  for seed in range(DRAWS))
    return plan.walk, rules, walks


def _view() -> FrameWalkView:
    """The plan every refusal is built on: the first genre's first gate plan."""
    return gate_plans(_GENRE)[0].walk


def _static_block(view: FrameWalkView) -> FrameWalkView:
    """`view` with its dominant block made a STATIC pedal: V held, every bar line inside it a forced hold."""
    pedals = list(view.pedals)
    pedals[view.block] = replace(pedals[view.block], changes_harmony=False)
    return replace(view, pedals=tuple(pedals))


def _chords(first: int) -> tuple[int, ...]:
    """The bars a device's chords fall on, one a bar from `first`."""
    return tuple(range(first, first + _CHORDS))


@pytest.mark.parametrize("genre, index", each_placement())
def check_every_draw_keeps_every_rule(genre: PassageGenre, index: int) -> None:
    """Each draw is walked through the walk's own `step`: every move allowed, every weight positive, every region
    closed on a V->I it has heard."""
    _view_, rules, walks = _draws(genre, index)
    for walk in walks:
        state = start_state(rules=rules)
        assert walk[0] == state[0] and walk[0] in rules[0].roots, "bar 1 is the one root its anchors admit"
        for bar in range(len(rules) - 1):
            stepped = step(rule=rules[bar], following=rules[bar + 1], grammar=grammar(genre), state=state,
                           root=walk[bar + 1])
            assert stepped is not None and stepped[0] > 0, f"bar line {bar + 1}|{bar + 2} broke a rule"
            state = stepped[1]
            assert state[1] or not rules[bar + 1].closes


@pytest.mark.parametrize("genre, index", each_placement())
def check_the_walk_is_seeded_and_varies_between_seeds(genre: PassageGenre, index: int) -> None:
    view, _rules, walks = _draws(genre, index)

    def drawn(seed: int) -> tuple[int, ...]:
        return draw_walk(plan=view, grammar=grammar(genre), rng=random.Random(seed), admits=view.admits,
                         guarded=view.guarded)

    assert drawn(7) == drawn(7)
    assert len(set(walks)) > DRAWS // 2, "the free bars must be drawn, not fixed"


def check_the_walk_numbers_degrees_as_the_mines_do() -> None:
    """The mines number a root by the corpus's `decorate_music.degree`; the walk may not import the corpus
    layer (A009), so it reads the natural scale instead. The two must agree on every root in every key, or
    the walk would draw from a grammar counted in another numbering."""
    from corpus.tools.canonical.decorate_music import degree
    for tonic in range(12):
        for mode in ("major", "minor"):
            for root in range(12):
                number, inflection = degree(root, tonic, mode)
                expected = NUMERALS[number - 1] if inflection == 0 else None
                assert token(root=root, key=(tonic, mode)) == expected, (tonic, mode, root)


# --- refusals: each ships the input it must reject ---------------------------------------------


def check_anchors_that_disagree_refuse() -> None:
    """The arrival inside a static pedal: the cadence's tonic and the pedal's V cannot both open it."""
    view = _view()
    cadence = next(span.first_bar for span in view.arch if span.name == CLOSE_ARCH)
    pedals = tuple(replace(p, changes_harmony=False) if p.first_bar == cadence else p for p in view.pedals)
    assert pedals != view.pedals, "the fixture needs the pedal run the arrival opens"
    with pytest.raises(AssertionError, match=f"bar {cadence} admits no root"):
        bar_rules(plan=replace(view, pedals=pedals), admits={}, guarded=frozenset())


def check_a_device_forced_against_a_static_hold_refuses() -> None:
    """A chain across a static pedal would have to move where the pedal holds."""
    view = _static_block(_view())
    bars = _chords(view.pedals[view.block].first_bar)
    chain = PlanDevice(kind="chain", classes=("falling_fifth",), first_bar=bars[0], last_bar=bars[-1], positions=bars)
    with pytest.raises(AssertionError, match="is forced to"):
        bar_rules(plan=replace(view, devices=(chain,)), admits={}, guarded=frozenset())


def check_a_line_both_forced_and_refused_refuses() -> None:
    """A sequence ending where a chain begins with its own class forces what the chain refuses."""
    view = _view()
    run = _chords(next(p.first_bar for p in view.phases if p.name == "statement"))
    chain = _chords(run[-1])
    devices = (PlanDevice(kind="sequence", classes=("falling_fifth", "rising_step"), first_bar=run[0],
                          last_bar=run[-1], positions=run),
               PlanDevice(kind="chain", classes=("falling_fifth",), first_bar=chain[0], last_bar=chain[-1],
                          positions=chain))
    with pytest.raises(AssertionError, match="which a device refuses there"):
        bar_rules(plan=replace(view, devices=devices), admits={}, guarded=frozenset())


def check_a_grammar_that_cannot_close_a_region_refuses() -> None:
    """Take V -> I out of the home key's mode and no home region can close on its cadence."""
    view, walked = _view(), grammar(_GENRE)
    mode = parse_key(view.home_key)[1]
    moves = {d: dict(row) for d, row in walked.moves[mode].items()}
    moves["V"] = {"II": 1}
    crippled = WalkGrammar(moves={**walked.moves, mode: moves},
                           leaves={**walked.leaves, mode: {**walked.leaves[mode], "V": 1}}, holds=walked.holds)
    with pytest.raises(AssertionError, match="no walk honours every anchor"):
        draw_walk(plan=view, grammar=crippled, rng=random.Random(1), admits={}, guarded=frozenset())


def check_a_forced_hold_is_never_a_move() -> None:
    """The walk's own step refuses a move across a static-pedal bar line."""
    rules = bar_rules(plan=_static_block(_view()), admits={}, guarded=frozenset())
    line = next(i for i, r in enumerate(rules) if r.link == HOLD)
    here = rules[line].roots[0]
    other = next(r for r in natural_scale(rules[line + 1].key) if r != here)
    assert step(rule=rules[line], following=rules[line + 1], grammar=grammar(_GENRE),
                state=(here, True, None, 0, False), root=other) is None
    assert NUMERALS[4] == token(root=here, key=rules[line].key), "a static pedal holds V"
