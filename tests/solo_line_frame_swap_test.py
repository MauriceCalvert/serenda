"""The SWAP test: every register decision of the frame moves with the instrument
(`docs/Tier3_Design/violin_prelude.md` S7.3, S11.9), for every genre on the passage engine (the harness,
`tests/solo_line_frame_fixtures.py`).

The genre's own instrument shifted down a fifth -- its compass and its open strings, seven semitones lower, built
here and never read from another instrument's file -- is set against the original: each gate key on the original,
and the key a fifth lower on the shifted one (`fifth_lower`). A frame in instrument coordinates must place both
alike: the same candidate, equal walk counts, every pitch it places (T, D, the apex, each pin, walker and bass)
seven semitones lower, every admitted root and every root no hold may enter on (`unheld`) a fifth lower, and every
walk drawn on the original the SAME walk on the
shifted one -- degree for degree, each bar line at the walk chain's own weight. (Not the same walk for the same
stream: a bar's roots are offered in pitch-class order, which a transposition permutes, so one seed picks
differently in two keys -- the walk's order, the cello's too, not a register decision.) A literal apex -- one pitch
whatever the instrument -- is the must-reject fixture (E007).
"""
from __future__ import annotations

import random
from dataclasses import replace

import pytest

from common.domain import FramePlan
from composition_model.solo_line_walk import draw_walk, start_state, step
from composition_model.solo_line_walk_anchors import natural_scale
from tests.solo_line_frame_fixtures import (SHIFT, PassageGenre, each_genre, each_placement, fifth_lower, forward,
                                            gate_placements, grammar, plan_rules, walks)

_PITCH_CLASSES = 12


def _moved(pitch: int | None) -> int | None:
    return None if pitch is None else pitch + SHIFT


def swap_faults(original: FramePlan, shifted: FramePlan) -> list[str]:
    """Every way `shifted` fails to be `original` a fifth lower."""
    faults = []
    if (shifted.candidate, shifted.skipped) != (original.candidate, original.skipped):
        faults.append(f"candidate #{shifted.candidate} against #{original.candidate}")
    for name in ("tonic", "dominant", "apex"):
        if getattr(shifted, name) != getattr(original, name) + SHIFT:
            faults.append(f"{name} {getattr(shifted, name)} is not {getattr(original, name)}{SHIFT}")
    moved = tuple(replace(p, bass=_moved(p.bass), pin=_moved(p.pin), walker=tuple(w + SHIFT for w in p.walker))
                  for p in original.passages)
    if shifted.passages != moved:
        faults.append(f"passages {shifted.passages} are not {moved}")
    fifth = {bar: frozenset((r + SHIFT) % _PITCH_CLASSES for r in roots) for bar, roots in original.walk.admits.items()}
    if dict(shifted.walk.admits) != fifth:
        faults.append("the admitted roots are not a fifth lower")
    refused = {bar: frozenset((r + SHIFT) % _PITCH_CLASSES for r in roots) for bar, roots in original.walk.unheld.items()}
    if dict(shifted.walk.unheld) != refused:
        faults.append("the roots no hold may enter on (`unheld`) are not a fifth lower")
    return faults


@pytest.mark.parametrize("genre, index", each_placement())
def check_the_frame_moves_with_the_instrument(genre: PassageGenre, index: int) -> None:
    key, draw, plan = gate_placements(genre)[index]
    shifted = fifth_lower(genre, plan)
    assert not swap_faults(plan, shifted), f"{key} {draw.timing} h{draw.head}: {swap_faults(plan, shifted)}"
    original, moved = plan_rules(genre, plan), plan_rules(genre, shifted)
    assert walks(forward(genre, *original)) == walks(forward(genre, *moved))
    for seed in genre.expected.seeds:
        degrees = draw_walk(plan=plan.walk, grammar=grammar(genre), rng=random.Random(seed), admits=plan.walk.admits,
                            guarded=plan.walk.guarded, unheld=plan.walk.unheld)
        assert _weights(genre, original, degrees) == _weights(genre, moved, degrees), (
            f"{key} seed {seed}: the walk {degrees} is not the same walk, weight for weight, a fifth lower")


def _weights(genre: PassageGenre, census: tuple, degrees: tuple[int, ...]) -> list[float]:
    """The walk chain's own weight for each bar line of the walk `degrees` (each a degree of its bar's key)
    under a plan's (bar rules, backward pass), refused if any step is illegal or leaves the live states."""
    rules, beta = census
    roots = [natural_scale(rule.key)[d - 1] for rule, d in zip(rules, degrees)]
    state = start_state(rules=rules)
    assert state[0] == roots[0] and state in beta[0]
    out = []
    for bar in range(len(rules) - 1):
        stepped = step(rule=rules[bar], following=rules[bar + 1], grammar=grammar(genre), state=state,
                       root=roots[bar + 1])
        assert stepped is not None and stepped[1] in beta[bar + 1], f"bar {bar + 2}: {degrees} does not walk"
        out.append(stepped[0])
        state = stepped[1]
    return out


@pytest.mark.parametrize("genre", each_genre())
def check_a_literal_apex_is_caught(genre: PassageGenre) -> None:
    _key, _draw, plan = gate_placements(genre)[0]
    shifted = fifth_lower(genre, plan)
    # The original placed on the shifted apex's own pitch: one apex whatever the instrument. Built on the original
    # side, which the plan's type admits in any genre -- the shifted instrument's compass may end under the
    # original's apex (the cello's: the apex seven or fewer below its compass top).
    literal = replace(plan, apex=shifted.apex)
    assert any(f.startswith("apex") for f in swap_faults(literal, shifted)), "a literal apex must be caught"
