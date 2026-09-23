"""The walk's rules are Bach's: his own downbeat grid obeys every one and is a draw the walk can make.

`docs/Tier3_Design/cello_prelude.md` S8.11 conditions the solo line's harmonic walk on the model's
architecture: the anchors (the tonic at both ends, V over a static pedal and at the dominant block, the
pedal inside the first chord of its run, the apex inside its bar's chord, a pivot on every region seam),
the model's devices as link classes at their bars, a V->I in every region and no run of one class past
two links outside a device. Each rule was read off the hand grid of both major models. This test re-reads
that grid (`census.yaml` `downbeats.grid`, the chord sounding at every downbeat, [HAND]) and walks it
through the walk's own `step`: every root must be one its bar admits, every bar line must link the way the
rules allow, every region must close on a V->I already heard, and the path must carry positive weight
under the promoted grammar. If a rule were invented rather than read, Bach's own prelude would fail it.
"""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from common.constants import KEY_PC
from composition_model.solo_line_plan import model_files, model_labels, model_metre, model_plan
from composition_model.solo_line_walk import State, step
from composition_model.solo_line_walk_grammar import load_walk_grammar
from composition_model.solo_line_walk_rules import bar_rules
from planner.key_journey_resolver import resolve_journey
from tests.solo_line_fixtures import MODELS, WALK_GRAMMAR

_CENSUS = Path(__file__).resolve().parents[2] / "data" / "mined" / "cello_preludes" / "census.yaml"


def _bach(bwv: str) -> tuple[object, list[int]]:
    """The model in its OWN key (no transposition) and Bach's downbeat roots, one per bar."""
    model = next(m for m in model_files(slice_name=MODELS) if m["identity"]["bwv"] == bwv)
    home = model["identity"]["home_key"].split()[0]
    plan = model_plan(model=model, home_key=home, key_path=resolve_journey(home, model_labels(model=model)),
                      metre=model_metre(model=model))
    census = yaml.safe_load(_CENSUS.read_text(encoding="utf-8"))
    grid = census["preludes"][f"BWV {bwv}"]["downbeats"]["grid"].split()
    roots = [KEY_PC[token.split(":")[1].split("/")[0]] for token in grid]
    assert [int(token.split(":")[0]) for token in grid] == list(range(1, plan.bars + 1)), "one root per bar"
    return plan, roots


@pytest.mark.parametrize("bwv", ["1007", "1009"])
def check_every_downbeat_root_is_one_its_bar_admits(bwv: str) -> None:
    plan, roots = _bach(bwv)
    for bar, (rule, root) in enumerate(zip(bar_rules(plan=plan, admits={}, guarded=frozenset()), roots), start=1):
        assert root in rule.roots, f"BWV {bwv} bar {bar}: Bach's root {root} is not among {rule.roots}"


@pytest.mark.parametrize("bwv", ["1007", "1009"])
def check_bachs_walk_is_a_draw_the_walk_can_make(bwv: str) -> None:
    """Every link allowed, every region closed on its V->I, and positive weight all the way."""
    plan, roots = _bach(bwv)
    rules = bar_rules(plan=plan, admits={}, guarded=frozenset())
    grammar = load_walk_grammar(slice_name=WALK_GRAMMAR)
    state: State = (roots[0], False, None, 0, False)
    for bar in range(len(rules) - 1):
        stepped = step(rule=rules[bar], following=rules[bar + 1], grammar=grammar, state=state, root=roots[bar + 1])
        assert stepped is not None, (
            f"BWV {bwv} bar line {bar + 1}|{bar + 2}: the rules forbid Bach's move {roots[bar]} -> {roots[bar + 1]}")
        weight, state = stepped
        assert weight > 0, f"BWV {bwv} bar line {bar + 1}|{bar + 2}: Bach's move has no weight in the grammar"
        assert state[1] or not rules[bar + 1].closes, (
            f"BWV {bwv} bar {bar + 2} closes its region before a V->I sounded in it")


def check_the_walk_numbers_degrees_as_the_mines_do() -> None:
    """The mines number a root by the corpus's `decorate_music.degree`; the walk may not import the corpus
    layer (A009), so it reads the natural scale instead. The two must agree on every root in every key, or
    the walk would draw from a grammar counted in another numbering."""
    from corpus.tools.canonical.decorate_music import degree
    from composition_model.solo_line_walk_anchors import NUMERALS, token
    for tonic in range(12):
        for mode in ("major", "minor"):
            for root in range(12):
                step, inflection = degree(root, tonic, mode)
                expected = NUMERALS[step - 1] if inflection == 0 else None
                assert token(root=root, key=(tonic, mode)) == expected, (tonic, mode, root)
