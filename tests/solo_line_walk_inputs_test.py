"""The walk interface a LINE ENGINE drives (`docs/Tier3_Design/violin_prelude.md` S11.6, V1 build step 2).

The harmonic walk (`docs/Tier3_Design/cello_prelude.md` S8.11) takes a line engine's own conditioning beside
the plan's anchors:

  * `WalkPlan`, exactly the ten plan fields the walk chain reads, which the frame's `FrameWalkView` satisfies
    (`solo_line_frame_test` holds the view's fields; the model plans' devices, an eleventh, left with the weave,
    `docs/Tier3_Design/cello_prelude_passage.md` S5.5);
  * `admits` (1-based bar -> roots): the roots the engine's surface can stand on at a bar. The anchors are
    computed once, by `admitted_roots`, which hands a placement search an EMPTY bar without refusing, and
    refused by `admitted`, which is what `bar_rules` calls;
  * `guarded` (1-based bars) and the walk state's `held`: a second consecutive hold into a guarded bar is
    refused, so a guarded passage never sounds one root three bars running. With nothing guarded every
    held state weighs what its unheld twin does, so a plan that guards nothing draws as it did before the flag;
  * `unheld` (guarded bar -> roots, C3, `cello_prelude_passage.md` S12): a hold into the bar on one of its roots is
    refused and every other link keeps its weight and state; a bar outside `guarded`, and a view naming a bar
    outside the piece, an unguarded bar, an empty root set or a root that is no pitch class, each refuse;
  * `plain` (1-based bars): never an applied dominant, and passed over before its coin is drawn.

The plan walked here is a FRAME's, with nothing conditioned: the first passage-engine genre's first gate plan (the
harness, `tests/solo_line_frame_fixtures.py`; the chain is shared, so the frame's plans exercise it,
`docs/Tier3_Design/cello_prelude_passage.md` S7.10). Every refusal ships the input it must reject (E007).
"""
from __future__ import annotations

import ast
import functools
import importlib
import random
from dataclasses import replace
from itertools import product
from pathlib import Path
from types import SimpleNamespace

import pytest

from common.domain import FrameWalkView, WalkPlan
from composition_model.solo_line_quality import applied_dominants, load_applied
from composition_model.solo_line_walk import backward, draw_walk, step, walk_roots
from composition_model.solo_line_walk_anchors import admitted, admitted_roots, bar_keys, natural_scale
from composition_model.solo_line_walk_grammar import WalkGrammar
from composition_model.solo_line_walk_grid import walk_grid
from composition_model.solo_line_walk_rules import BarRule, bar_rules
from tests.solo_line_frame_fixtures import GENRES, gate_plans, grammar
from theory.harmony_scale import parse_key
from theory.root_motion import LINK_CLASSES, TRITONE

# The modules of the walk chain, whose every `plan` parameter is a `WalkPlan`.
_CHAIN = ("solo_line_walk_anchors", "solo_line_walk_rules", "solo_line_walk", "solo_line_quality",
          "solo_line_walk_grid")
_C_MAJOR = (0, "major")
_SCALE = tuple(natural_scale(_C_MAJOR))
_TONIC, _DOMINANT = _SCALE[0], _SCALE[4]
_RUNS = range(4)                                  # every run length the walk tells apart
_LASTS = (None,) + LINK_CLASSES + (TRITONE,)      # every last-link class a state carries
_PASSAGE = range(2, 8)                            # a guarded passage of the hand-built walk: bars 2-7
_DRAWS = 300
_GENRE = GENRES[0]                                # the genre whose gate plan is walked: the chain is every genre's


def _members() -> tuple[str, ...]:
    return tuple(name for name, value in vars(WalkPlan).items() if isinstance(value, property))


def _grammar() -> WalkGrammar:
    return grammar(_GENRE)


@functools.lru_cache(maxsize=None)
def _frame() -> tuple[FrameWalkView, tuple[BarRule, ...], list]:
    """The genre's first gate plan with nothing conditioned: its walk view, its bar rules and the backward weights."""
    plan = gate_plans(_GENRE)[0].walk
    rules = bar_rules(plan=plan, admits={}, guarded=frozenset(), unheld={})
    return plan, rules, backward(rules=rules, grammar=_grammar())


def _bar(*, guard: bool, closes: bool) -> BarRule:
    """A free bar of C major: every natural-scale root, its link drawn by the grammar."""
    return BarRule(key=_C_MAJOR, region=0, closes=closes, roots=_SCALE, link=None, guard=guard, unheld=frozenset())


def _passage(*, guarded: bool) -> tuple[BarRule, ...]:
    """Eight free bars of C major, the last closing the region; bars 3-7, the passage 2-7 but its first,
    guarded when `guarded`."""
    return tuple(_bar(guard=guarded and bar in _PASSAGE and bar != _PASSAGE[0], closes=bar == 8)
                 for bar in range(1, 9))


def _triples(walk: list[int]) -> int:
    """How many times three bars in a row of the passage sound one root."""
    return sum(len({walk[bar - 1], walk[bar], walk[bar + 1]}) == 1 for bar in _PASSAGE[:-2])


def _reads(source: str) -> tuple[set[str], set[str]]:
    """The `plan.<field>` reads of every function taking a `plan`, and the functions whose `plan` is not
    typed `WalkPlan`."""
    reads: set[str] = set()
    untyped: set[str] = set()
    for node in (n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef)):
        plan = next((a for a in node.args.args + node.args.kwonlyargs if a.arg == "plan"), None)
        if plan is None:
            continue
        if plan.annotation is None or ast.unparse(plan.annotation) != "WalkPlan":
            untyped.add(node.name)
        reads |= {n.attr for n in ast.walk(node)
                  if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "plan"}
    return reads, untyped


class _Coins:
    """An rng whose every coin lands 0.0, so every eligible bar with a share becomes applied, counting its
    coins."""

    def __init__(self) -> None:
        self.drawn = 0

    def random(self) -> float:
        self.drawn += 1
        return 0.0


# --- the plan the walk reads ------------------------------------------------------------------------


def check_the_walk_chain_reads_exactly_the_walk_plan() -> None:
    """Every `plan` the chain takes is a `WalkPlan`, and between them they read every field and no other."""
    reads: set[str] = set()
    for name in _CHAIN:
        found, untyped = _reads(Path(importlib.import_module(f"composition_model.{name}").__file__)
                                .read_text(encoding="utf-8"))
        assert not untyped, f"{name}: {sorted(untyped)} take a `plan` not typed WalkPlan"
        reads |= found
    assert reads == set(_members()), f"the chain reads {sorted(reads)}; WalkPlan names {sorted(_members())}"


def check_the_reader_refuses_a_field_outside_and_a_plan_typed_otherwise() -> None:
    """The scan above is falsifiable: a read past the Protocol and a `plan` typed as a concrete plan are seen."""
    assert _reads("def f(*, plan: WalkPlan) -> int:\n    return plan.apex\n") == ({"apex"}, set())
    assert _reads("def g(*, plan: FramePlan) -> int:\n    return plan.bars\n") == ({"bars"}, {"g"})


def check_the_chain_walks_a_plan_carrying_only_the_walk_plan_fields() -> None:
    """A bare object with the ten fields walks, colours and builds its grid exactly as the frame's view does."""
    plan, _rules, _beta = _frame()
    bare = SimpleNamespace(**{name: getattr(plan, name) for name in _members()})
    shares = load_applied(slice_name=_GENRE.walk_grammar)

    def chain(walked: object) -> tuple:
        rng = random.Random(3)
        walk = draw_walk(plan=walked, grammar=_grammar(), rng=rng, admits={}, guarded=frozenset(), unheld={})
        secondaries = applied_dominants(plan=walked, walk=walk, shares=shares, rng=rng, plain=frozenset())
        return walk, secondaries, walk_grid(plan=walked, walk=walk, secondaries=secondaries,
                                            key_journey=[(r.first_bar, r.key) for r in plan.regions], cadences=[])

    assert chain(bare) == chain(plan)


def check_bar_keys_reads_every_bar_in_the_region_holding_it() -> None:
    """Over every gate plan of the genre, each a walk across several key regions."""
    for plan in (placed.walk for placed in gate_plans(_GENRE)):
        assert len(plan.regions) > 1, f"{plan.model}: one key region has no seam for bar_keys to read across"
        keys, regions = bar_keys(plan=plan)
        assert len(keys) == len(regions) == plan.bars
        for bar, (key, index) in enumerate(zip(keys, regions), start=1):
            region = plan.regions[index]
            assert region.first_bar <= bar <= region.last_bar and key == parse_key(region.key), (plan.model, bar)
        assert sorted(set(regions)) == list(range(len(plan.regions))), plan.model


# --- admits: the anchors computed once, refused once ---------------------------------------------


def check_an_empty_bar_is_visible_to_the_search_without_refusing() -> None:
    """A bar `admits` empties comes back EMPTY from `admitted_roots`, every other bar untouched; only
    `admitted` -- and so `bar_rules` -- refuses it, naming the bar."""
    plan, rules, _beta = _frame()
    keys, regions = bar_keys(plan=plan)
    free = admitted_roots(plan=plan, keys=keys, regions=regions, admits={})
    assert [tuple(sorted(roots)) for roots in free] == [rule.roots for rule in rules], (
        "with nothing admitted, the search and the rules must read the same anchors")
    bar = next(b for b, roots in enumerate(free, start=1) if len(roots) > 1)
    off_scale = frozenset(range(12)) - frozenset(natural_scale(keys[bar - 1]))
    emptied = admitted_roots(plan=plan, keys=keys, regions=regions, admits={bar: off_scale})
    assert emptied[bar - 1] == frozenset()
    assert emptied[:bar - 1] + emptied[bar:] == free[:bar - 1] + free[bar:], "only the admitted bar narrows"
    with pytest.raises(AssertionError, match=f"bar {bar} admits no root.*the line engine admits there"):
        admitted(plan=plan, keys=keys, regions=regions, admits={bar: off_scale})
    with pytest.raises(AssertionError, match=f"bar {bar} admits no root"):
        bar_rules(plan=plan, admits={bar: off_scale}, guarded=frozenset(), unheld={})


def check_admits_narrows_its_bar_and_every_draw_keeps_to_it() -> None:
    """Pin a free bar to the root an unconditioned draw took there: the anchors narrow to it and every
    conditioned draw sounds it."""
    plan, rules, beta = _frame()
    keys, regions = bar_keys(plan=plan)
    bar = next(b for b, rule in enumerate(rules, start=1) if len(rule.roots) > 2)
    kept = frozenset({walk_roots(rules=rules, grammar=_grammar(), beta=beta, rng=random.Random(5))[bar - 1]})
    off_scale = frozenset(range(12)) - frozenset(natural_scale(keys[bar - 1]))
    narrowed = admitted_roots(plan=plan, keys=keys, regions=regions, admits={bar: kept | off_scale})
    assert narrowed[bar - 1] == kept, "a root the anchors refuse is never admitted"
    conditioned = bar_rules(plan=plan, admits={bar: kept}, guarded=frozenset(), unheld={})
    assert conditioned[bar - 1].roots == tuple(kept)
    assert conditioned[:bar - 1] + conditioned[bar:] == rules[:bar - 1] + rules[bar:], "only its bar narrows"
    walk = draw_walk(plan=plan, grammar=_grammar(), rng=random.Random(0), admits={bar: kept}, guarded=frozenset(),
                     unheld={})
    assert natural_scale(keys[bar - 1])[walk[bar - 1] - 1] in kept, f"draw_walk left bar {bar}"
    beta_kept = backward(rules=conditioned, grammar=_grammar())
    for seed in range(_DRAWS):
        roots = walk_roots(rules=conditioned, grammar=_grammar(), beta=beta_kept, rng=random.Random(seed))
        assert roots[bar - 1] in kept, f"seed {seed} left bar {bar}"


def check_a_bar_outside_the_piece_refuses() -> None:
    """The line engine's bars are 1-based; bar 0 or one past the end is a caller keyed wrong."""
    plan, _rules, _beta = _frame()
    keys, regions = bar_keys(plan=plan)
    with pytest.raises(AssertionError, match="key it by 1-based bar"):
        admitted_roots(plan=plan, keys=keys, regions=regions, admits={0: frozenset({_TONIC})})
    with pytest.raises(AssertionError, match="key it by 1-based bar"):
        bar_rules(plan=plan, admits={}, guarded=frozenset({plan.bars + 1}), unheld={})
    with pytest.raises(AssertionError, match="key it by 1-based bar"):
        applied_dominants(plan=plan, walk=(1,) * plan.bars, shares=load_applied(slice_name=_GENRE.walk_grammar),
                          rng=_Coins(), plain=frozenset({0}))


# --- the guard -------------------------------------------------------------------------------------


def check_the_guard_refuses_exactly_the_link_completing_three_identical_bars() -> None:
    """Over every state and every root: into a guarded bar, the link is refused exactly when it is a hold
    from a bar itself entered by a guarded hold; every other link keeps its unguarded weight and state,
    and marks `held` exactly when it is a hold into a guarded bar."""
    here = _bar(guard=True, closes=False)
    refused = 0
    for guard in (False, True):
        following = _bar(guard=guard, closes=False)
        for state in product(_SCALE, (False, True), _LASTS, _RUNS, (False, True)):
            for root in following.roots:
                open_ = step(rule=here, following=replace(following, guard=False), grammar=_grammar(),
                             state=state, root=root)
                got = step(rule=here, following=following, grammar=_grammar(), state=state, root=root)
                if root == state[0] and state[4] and guard:
                    assert got is None, f"{state} -> {root}: a third identical bar was let through"
                    refused += open_ is not None
                    continue
                assert (got is None) == (open_ is None), f"{state} -> {root}: the guard changed a legal link"
                assert got is None or (got[0] == open_[0] and got[1][:4] == open_[1][:4]
                                       and got[1][4] == (root == state[0] and guard)), f"{state} -> {root}"
    assert refused > 0, "no hold the grammar allows was refused, so the guard was never tested"


def check_the_guard_walks_two_identical_bars_and_refuses_the_third() -> None:
    """Bars 2-4 of a passage opening at bar 2, bars 3 and 4 guarded: I I I is refused at 3|4, a move clears it."""
    before, first = _bar(guard=False, closes=False), _bar(guard=False, closes=False)
    second, third = _bar(guard=True, closes=False), _bar(guard=True, closes=False)
    stepped = step(rule=before, following=first, grammar=_grammar(),
                   state=(_TONIC, False, None, 0, False), root=_TONIC)
    assert stepped is not None and stepped[1][4] is False, "a hold into a passage's first bar is not guarded"
    stepped = step(rule=first, following=second, grammar=_grammar(), state=stepped[1], root=_TONIC)
    assert stepped is not None and stepped[1][4] is True, "two identical bars of a passage are allowed"
    assert step(rule=second, following=third, grammar=_grammar(), state=stepped[1], root=_TONIC) is None
    moved = step(rule=second, following=third, grammar=_grammar(), state=stepped[1], root=_DOMINANT)
    assert moved is not None and moved[1][4] is False, "a move out of the held bar is allowed and clears it"


def check_a_guarded_passage_never_sounds_one_root_three_bars_running() -> None:
    """Drawn end to end: unguarded, the grammar's holds put three identical bars in the passage; guarded,
    no draw does."""
    counts = {}
    for guarded in (False, True):
        rules = _passage(guarded=guarded)
        beta = backward(rules=rules, grammar=_grammar())
        counts[guarded] = sum(_triples(walk_roots(rules=rules, grammar=_grammar(), beta=beta,
                                                  rng=random.Random(seed))) for seed in range(_DRAWS))
    assert counts[False] > 0, "the fixture never holds twice, so it cannot show the guard"
    assert counts[True] == 0, f"{counts[True]} draws held one root three bars running in a guarded passage"


def check_held_states_mirror_the_unheld_ones_when_nothing_is_guarded() -> None:
    """With no guard a held state weighs exactly what its unheld twin does at every bar, so the draw -- which
    starts unheld and never sets it -- takes what it took before the flag existed. A guard breaks the mirror."""
    _plan, _rules, beta = _frame()
    for bar, live in enumerate(beta, start=1):
        unheld = {state[:4]: weight for state, weight in live.items() if not state[4]}
        held = {state[:4]: weight for state, weight in live.items() if state[4]}
        assert unheld and held == unheld, f"bar {bar}: a held state weighs other than its unheld twin"
    guarded = backward(rules=_passage(guarded=True), grammar=_grammar())
    assert any({s[:4]: w for s, w in live.items() if s[4]} != {s[:4]: w for s, w in live.items() if not s[4]}
               for live in guarded), "a guard must make some held state weigh differently"


def check_an_unheld_root_refuses_exactly_the_hold_on_it() -> None:
    """Over every state and every root, into a guarded bar whose `unheld` names the tonic: the link is refused exactly
    when it is a hold on the tonic, and every other link -- a hold on another root, every move -- is the one the bar
    takes with nothing unheld, weight and state (must-accept); a hold the grammar allows is refused somewhere, so the
    rule is tested."""
    here = _bar(guard=True, closes=False)
    following = _bar(guard=True, closes=False)
    unheld = replace(following, unheld=frozenset({_TONIC}))
    refused = kept = 0
    for state in product(_SCALE, (False, True), _LASTS, _RUNS, (False, True)):
        for root in following.roots:
            open_ = step(rule=here, following=following, grammar=_grammar(), state=state, root=root)
            got = step(rule=here, following=unheld, grammar=_grammar(), state=state, root=root)
            if root == state[0] == _TONIC:
                assert got is None, f"{state} -> {root}: a hold on an unheld root was let through"
                refused += open_ is not None
                continue
            assert got == open_, f"{state} -> {root}: `unheld` changed a link it does not name"
            kept += got is not None and root == state[0]
    assert refused > 0 and kept > 0, "no allowed hold was refused, or no other hold kept: the fixture tests nothing"


def check_unheld_off_the_guarded_bars_refuses() -> None:
    """`bar_rules` refuses an `unheld` bar the guard does not watch; the frame's view refuses one outside the piece, off
    `guarded`, with no root, or with a root that is no pitch class."""
    plan, _rules, _beta = _frame()
    with pytest.raises(AssertionError, match="that are not guarded"):
        bar_rules(plan=plan, admits={}, guarded=frozenset({2}), unheld={3: frozenset({_TONIC})})
    for guarded, unheld in ((frozenset({2}), {plan.bars + 1: frozenset({_TONIC})}),
                            (frozenset({2}), {3: frozenset({_TONIC})}), (frozenset({2}), {2: frozenset()}),
                            (frozenset({2}), {2: frozenset({12})})):
        with pytest.raises(AssertionError, match="outside 1-|`unheld` maps GUARDED bars"):
            replace(plan, guarded=guarded, unheld=unheld)
    assert replace(plan, guarded=frozenset({2}), unheld={2: frozenset({_TONIC})}).unheld == {2: frozenset({_TONIC})}


# --- plain -----------------------------------------------------------------------------------------


def check_a_plain_bar_is_never_applied_and_spends_no_coin() -> None:
    """Every coin lands, so every eligible bar with a share is applied: keeping one of them plain removes
    exactly it and exactly one coin; keeping every bar plain draws none."""
    plan, rules, beta = _frame()
    shares = load_applied(slice_name=_GENRE.walk_grammar)
    walk: tuple[int, ...] = ()
    applied: dict[int, tuple[str, str]] = {}
    coins = _Coins()
    for seed in range(_DRAWS):
        roots = walk_roots(rules=rules, grammar=_grammar(), beta=beta, rng=random.Random(seed))
        walk = tuple(natural_scale(rule.key).index(root) + 1 for root, rule in zip(roots, rules))
        coins = _Coins()
        applied = applied_dominants(plan=plan, walk=walk, shares=shares, rng=coins, plain=frozenset())
        if applied:
            break
    assert applied, "no draw reached an applied dominant, so plain cannot be shown"
    bar = min(applied)
    fewer = _Coins()
    kept = applied_dominants(plan=plan, walk=walk, shares=shares, rng=fewer, plain=frozenset({bar}))
    assert kept == {b: v for b, v in applied.items() if b != bar}, "only the plain bar may change"
    assert fewer.drawn == coins.drawn - 1, "a plain bar is passed over BEFORE its coin"
    none = _Coins()
    assert applied_dominants(plan=plan, walk=walk, shares=shares, rng=none,
                             plain=frozenset(range(1, plan.bars + 1))) == {} and none.drawn == 0
