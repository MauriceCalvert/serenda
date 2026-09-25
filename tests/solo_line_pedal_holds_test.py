"""THE WALK'S HOLDS PER PEDAL (C3, `docs/Tier3_Design/cello_prelude_passage.md` S12; `frame.yaml` `pedal_holds`), for
every genre on the passage engine (the harness, `tests/solo_line_frame_fixtures.py`).

`solo_line_frame_keys.walk_guards` is the one definition the placement search and the placed plan read: every fall
bar but each passage's first is GUARDED, and a fall over a PEDAL refuses, at its guarded bars, the holds its pedal's
rule names -- `once` none (V1's guard alone), `never` every root, `never_on_root` the chord on the pedal's own pitch
class. A fall over a free bass names no pedal and keeps the guard alone. Held here:

  * on every gate placement, the placed plan's `unheld` is the committed rules' derivation, bar by bar, written out
    here from the rule's own words (every pedal fall's guarded bars, the roots its rule names; no free-bass fall);
  * on each genre's first gate placement, every rule of `PEDAL_HOLDS` stated for every pedal gives that derivation;
  * MUST-ACCEPT (the synthesis S10): under `never_on_root` a statement V -> V hold into a guarded bar is admitted and
    the I -> I hold refused; under `never` both are refused; under `once` both are admitted;
  * MUST-REJECT: a rule the walk does not implement refuses in `walk_guards`, naming the rules, and so does a pedal
    fall over a free bass (the pedal's own pitch is its pinned bass).
"""
from __future__ import annotations

from dataclasses import replace

import pytest

from common.domain import FramePlan
from composition_model.solo_line_frame_keys import NEVER, NEVER_ON_ROOT, ONCE, PEDAL_HOLDS, walk_guards
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_frame_view import section_spans
from composition_model.solo_line_walk_anchors import natural_scale
from composition_model.solo_line_walk_rules import bar_rules
from composition_model.solo_line_walk import step
from tests.solo_line_frame_fixtures import (GENRES, PassageGenre, each_genre, each_placement, gate_placements,
                                            gate_plans, grammar)
from theory.harmony_scale import parse_key

_PITCH_CLASSES = 12
_TONIC, _DOMINANT = 0, 4            # scale indexes of I and V
_STATEMENT = "statement"


def _derived(plan: FramePlan, pedal_holds: dict[str, str]) -> dict[int, frozenset[int]]:
    """`unheld` from the rule's own words: each guarded bar of a fall whose section names a pedal, the roots that
    pedal's rule refuses -- none under `once`, every pitch class under `never`, the pedal's own (its pinned bass's)
    under `never_on_root` -- and no bar refusing none."""
    spans = section_spans(draw=plan.draw, rules=load_frame_rules(slice_name=plan.draw.slice_name))
    pedal = {s.role: s.pedal for s, _a, _b in spans}
    out: dict[int, frozenset[int]] = {}
    for p in (p for p in plan.passages if p.figure == "fall" and pedal[p.role] is not None):
        rule = pedal_holds[pedal[p.role].name]
        roots = {ONCE: frozenset(), NEVER: frozenset(range(_PITCH_CLASSES)),
                 NEVER_ON_ROOT: frozenset({p.bass % _PITCH_CLASSES})}[rule]
        out.update({bar: roots for bar in range(p.first_bar + 1, p.last_bar + 1) if roots})
    return out


def _guards(plan: FramePlan, pedal_holds: dict[str, str]) -> tuple[frozenset[int], dict[int, frozenset[int]]]:
    spans = section_spans(draw=plan.draw, rules=load_frame_rules(slice_name=plan.draw.slice_name))
    return walk_guards(spans=spans, passages=plan.passages, pedal_holds=pedal_holds)


@pytest.mark.parametrize("genre, index", each_placement())
def check_every_placed_plan_refuses_the_holds_its_pedals_name(genre: PassageGenre, index: int) -> None:
    _key, _draw, plan = gate_placements(genre)[index]
    committed = dict(load_frame_rules(slice_name=genre.slice).pedal_holds)
    assert dict(plan.walk.unheld) == _derived(plan, committed)
    assert plan.walk.guarded == frozenset(b for p in plan.passages if p.figure == "fall"
                                          for b in range(p.first_bar + 1, p.last_bar + 1))


def _each_rule() -> list[object]:
    return [pytest.param(genre, rule, id=f"{genre.stem}-{rule}") for genre in GENRES for rule in PEDAL_HOLDS]


@pytest.mark.parametrize("genre, rule", _each_rule())
def check_each_rule_refuses_what_it_names(genre: PassageGenre, rule: str) -> None:
    """Every pedal stated `rule`: `walk_guards` gives the derivation, a free-bass fall is never named, and the guard is
    every fall bar but each passage's first whatever the rule."""
    plan = gate_plans(genre)[0]
    stated = {name: rule for name in load_frame_rules(slice_name=genre.slice).pedal_holds}
    guarded, unheld = _guards(plan, stated)
    assert unheld == _derived(plan, stated) and guarded == plan.walk.guarded
    free = {b for p in plan.passages if p.figure == "fall" and p.bass is None for b in range(p.first_bar, p.last_bar + 1)}
    assert free and not free & set(unheld), "a free-bass fall names no pedal and keeps the guard alone"
    assert (rule == ONCE) == (not unheld), f"{rule}: {unheld}"


def _statement_hold(genre: PassageGenre, rule: str) -> tuple[object, object]:
    """(the V -> V hold, the I -> I hold) into the first guarded statement bar admitting both, on the genre's first gate
    placement with the statement's pedal stated `rule` (every other pedal `once`): each `step`'s result."""
    plan = gate_plans(genre)[0]
    rules = load_frame_rules(slice_name=genre.slice)
    stated = {name: ONCE for name in rules.pedal_holds} | {
        next(s.pedal.name for s in rules.sections if s.role == _STATEMENT): rule}
    guarded, unheld = _guards(plan, stated)
    bars = bar_rules(plan=plan.walk, admits=plan.walk.admits, guarded=guarded, unheld=unheld)
    statement = next(p for p in plan.passages if p.role == _STATEMENT)
    scale = natural_scale(parse_key(plan.home_key))
    tonic, dominant = scale[_TONIC], scale[_DOMINANT]
    bar = next(b for b in range(statement.first_bar + 1, statement.last_bar + 1)
               if {tonic, dominant} <= set(bars[b - 2].roots) & set(bars[b - 1].roots))
    held = tuple(step(rule=bars[bar - 2], following=bars[bar - 1], grammar=grammar(genre),
                      state=(root, False, None, 0, False), root=root) for root in (dominant, tonic))
    return held


@pytest.mark.parametrize("genre", each_genre())
def check_never_on_root_admits_the_statements_v_v_hold(genre: PassageGenre) -> None:
    """MUST-ACCEPT (synthesis S10): over the statement's tonic pedal, `never_on_root` refuses I -> I and admits V -> V
    (a held V over the tonic pedal re-sounds its bar, the registered E-flat 4 = 3); `never` refuses both; `once`, V1's
    guard, admits both (the first hold into the passage)."""
    v_on_root, i_on_root = _statement_hold(genre, NEVER_ON_ROOT)
    v_never, i_never = _statement_hold(genre, NEVER)
    v_once, i_once = _statement_hold(genre, ONCE)
    assert v_once is not None and i_once is not None and v_once[0] > 0 and i_once[0] > 0, "the fixture holds nothing"
    assert v_on_root == v_once and i_on_root is None
    assert v_never is None and i_never is None


@pytest.mark.parametrize("genre", each_genre())
def check_a_rule_the_walk_does_not_implement_refuses(genre: PassageGenre) -> None:
    """MUST-REJECT: `twice` is no rule the walk implements, and a pedal fall standing on a free bass has no pedal pitch
    to refuse; each refuses in `walk_guards`, naming the fix."""
    plan = gate_plans(genre)[0]
    names = load_frame_rules(slice_name=genre.slice).pedal_holds
    with pytest.raises(AssertionError, match="a pedal's hold rule is one of"):
        _guards(plan, {name: "twice" for name in names})
    statement = next(p for p in plan.passages if p.role == _STATEMENT)
    freed = replace(plan, passages=tuple(replace(p, bass=None) if p is statement else p for p in plan.passages))
    with pytest.raises(AssertionError, match="a fall naming a pedal stands on"):
        _guards(freed, {name: NEVER for name in names})
