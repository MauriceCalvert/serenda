"""The SWAP test: every register decision of the frame moves with the instrument
(`docs/Tier3_Design/violin_prelude.md` S7.3, S11.9).

The slice's own instrument shifted down a fifth -- its compass and its open strings, seven semitones lower,
built here and never read from another instrument's file -- is set against the original: each gate key on the
original, and the key a fifth lower on the shifted one. A frame in instrument coordinates must place both
alike: the same candidate, equal walk counts, every pitch it places (T, D, the apex, each pin, walker and
bass) seven semitones lower, every admitted root a fifth lower, and every walk drawn on the original the SAME
walk on the shifted one -- degree for degree, each bar line at the walk chain's own weight. (Not the same walk
for the same stream: a bar's roots are offered in pitch-class order, which a transposition permutes, so one
seed picks differently in two keys -- the walk's order, the cello's too, not a register decision.) A literal
apex -- one pitch whatever the instrument -- is the must-reject fixture (E007).
"""
from __future__ import annotations

import random
from dataclasses import replace

import pytest

from common.domain import FramePlan
from composition_model.solo_line_frame import placed_frame
from composition_model.solo_line_walk import draw_walk, start_state, step
from composition_model.solo_line_walk_anchors import natural_scale
from tests.solo_line_frame_fixtures import (COMPASS, OPEN_STRINGS, SEEDS, WALK_GRAMMAR, forward, gate_placements,
                                            grammar, plan_rules, walks)

_SHIFT = -7
_PITCH_CLASSES = 12
_FIFTH_BELOW = {"B": "E", "G": "C", "Bb": "Eb", "Bm": "Em"}


def _shifted(plan: FramePlan) -> FramePlan:
    return placed_frame(draw=plan.draw, home_key=_FIFTH_BELOW[plan.home_key],
                        open_strings=frozenset(p + _SHIFT for p in OPEN_STRINGS),
                        compass=(COMPASS[0] + _SHIFT, COMPASS[1] + _SHIFT), walk_grammar=WALK_GRAMMAR)


def _moved(pitch: int | None) -> int | None:
    return None if pitch is None else pitch + _SHIFT


def swap_faults(original: FramePlan, shifted: FramePlan) -> list[str]:
    """Every way `shifted` fails to be `original` a fifth lower."""
    faults = []
    if (shifted.candidate, shifted.skipped) != (original.candidate, original.skipped):
        faults.append(f"candidate #{shifted.candidate} against #{original.candidate}")
    for name in ("tonic", "dominant", "apex"):
        if getattr(shifted, name) != getattr(original, name) + _SHIFT:
            faults.append(f"{name} {getattr(shifted, name)} is not {getattr(original, name)}{_SHIFT}")
    moved = tuple(replace(p, bass=_moved(p.bass), pin=_moved(p.pin), walker=tuple(w + _SHIFT for w in p.walker))
                  for p in original.passages)
    if shifted.passages != moved:
        faults.append(f"passages {shifted.passages} are not {moved}")
    fifth = {bar: frozenset((r + _SHIFT) % _PITCH_CLASSES for r in roots) for bar, roots in original.walk.admits.items()}
    if dict(shifted.walk.admits) != fifth:
        faults.append("the admitted roots are not a fifth lower")
    return faults


@pytest.mark.parametrize("index", range(14))
def check_the_frame_moves_with_the_instrument(index: int) -> None:
    key, draw, plan = gate_placements()[index]
    shifted = _shifted(plan)
    assert not swap_faults(plan, shifted), f"{key} {draw.timing} h{draw.head}: {swap_faults(plan, shifted)}"
    original, moved = plan_rules(plan), plan_rules(shifted)
    assert walks(forward(*original)) == walks(forward(*moved))
    for seed in SEEDS:
        degrees = draw_walk(plan=plan.walk, grammar=grammar(), rng=random.Random(seed), admits=plan.walk.admits,
                            guarded=plan.walk.guarded)
        assert _weights(original, degrees) == _weights(moved, degrees), (
            f"{key} seed {seed}: the walk {degrees} is not the same walk, weight for weight, a fifth lower")


def _weights(census: tuple, degrees: tuple[int, ...]) -> list[float]:
    """The walk chain's own weight for each bar line of the walk `degrees` (each a degree of its bar's key)
    under a plan's (bar rules, backward pass), refused if any step is illegal or leaves the live states."""
    rules, beta = census
    roots = [natural_scale(rule.key)[d - 1] for rule, d in zip(rules, degrees)]
    state = start_state(rules=rules)
    assert state[0] == roots[0] and state in beta[0]
    out = []
    for bar in range(len(rules) - 1):
        stepped = step(rule=rules[bar], following=rules[bar + 1], grammar=grammar(), state=state, root=roots[bar + 1])
        assert stepped is not None and stepped[1] in beta[bar + 1], f"bar {bar + 2}: {degrees} does not walk"
        out.append(stepped[0])
        state = stepped[1]
    return out


def check_a_literal_apex_is_caught() -> None:
    _key, _draw, plan = gate_placements()[0]
    shifted = _shifted(plan)
    literal = replace(shifted, apex=plan.apex)
    assert any(f.startswith("apex") for f in swap_faults(plan, literal)), "a literal apex must be caught"
