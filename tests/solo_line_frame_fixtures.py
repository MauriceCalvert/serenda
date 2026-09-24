"""What the passage engine's FRAME tests share (`docs/Tier3_Design/violin_prelude.md` S11.6, S11.10 step 4):
the slice, its instrument, the walk grammar, the gate, the combination draws, and the exact walk census.

All three are read off the roster's genres on the PASSAGE line engine (`engine_field`, as the weave's own
fixtures read the weave's), so no test names a genre or an instrument (M010): the SLICE is the genre's
`plan_models:`, the WALK GRAMMAR its `walk_grammar:` (PROVISIONAL in V1, S11.7), and the INSTRUMENT the one
voice its `consort:` binds -- the instrument a compose scores the line on. A brief built in a test states the
genre's `base_subdivision:` too (SUBDIVISION), the grain the engine holds the surface's to.

THE CENSUS is exact: the walk chain's own `step` run forward from `start_state` through the live states of
`backward`, counting every walk (never a sample). A walk's free ranks are held to `ranks_hold`, the same
function the walk's conditioning admits on (A007).

NOT collected (no `_test` suffix).
"""
from __future__ import annotations

import functools
from collections.abc import Callable

from common.domain import FrameDraw, FramePlan
from composition_model.solo_line_frame import drawn_frame, placed_frame
from composition_model.solo_line_frame_walk import ranks_hold
from composition_model.solo_line_passage_engine import PassageEngine
from composition_model.solo_line_walk import State, backward, start_state, step
from composition_model.solo_line_walk_grammar import WalkGrammar, load_walk_grammar
from composition_model.solo_line_walk_rules import BarRule, bar_rules
from driver_scoring import scoring_from_instrumentation
from mix.consort_loader import load_consort_binding
from tests.genre_fixture import engine_field
from theory.harmony_scale import parse_key

_FORM = "solo_line"
ENGINE = PassageEngine.name
SLICE = str(engine_field(form=_FORM, engine=ENGINE, field="plan_models"))
WALK_GRAMMAR = str(engine_field(form=_FORM, engine=ENGINE, field="walk_grammar"))
SUBDIVISION = int(engine_field(form=_FORM, engine=ENGINE, field="base_subdivision"))
INSTRUMENT = load_consort_binding(str(engine_field(form=_FORM, engine=ENGINE, field="consort")),
                                  voice_count=1).instruments[0]
_SCORING = scoring_from_instrumentation((INSTRUMENT,))
COMPASS: tuple[int, int] = _SCORING.voice_compass()[0]
OPEN_STRINGS: frozenset[int] = _SCORING.voice_open_strings()[0]
SEEDS = range(1000, 1040)
# The gate (S11.0, the E-slot ruling): a sharp key, the open-string tonic low, a flat key, and minor.
GATE = ("B", "G", "Bb", "Bm")
# Every key-free combination a draw can take: a mode, its timing, the head's length.
COMBINATIONS = (("major", "early", 1), ("major", "early", 2), ("major", "late", 1), ("major", "late", 2),
                ("minor", "early", 1), ("minor", "early", 2))


def combination_draw(mode: str, timing: str, head: int) -> FrameDraw:
    """The draw of the lowest seed in `SEEDS` that takes this combination -- read from the draw alone, as a
    pre-registration reads its seeds (S11.12)."""
    found = [d for d in (drawn_frame(slice_name=SLICE, seed=s, mode=mode) for s in SEEDS)
             if (d.timing, d.head) == (timing, head)]
    assert found, f"no seed in {SEEDS} draws {mode} {timing} head {head}; widen the sweep"
    return found[0]


def gate_placements() -> list[tuple[str, FrameDraw, FramePlan]]:
    """The fourteen gate placements: every combination of each gate key's mode, placed in that key."""
    return [(key, draw, place(draw=draw, home_key=key)) for key in GATE
            for draw in (combination_draw(*c) for c in COMBINATIONS if c[0] == parse_key(key)[1])]


def place(*, draw: FrameDraw, home_key: str) -> FramePlan:
    """`draw` placed in `home_key` on the slice's own instrument."""
    return placed_frame(draw=draw, home_key=home_key, open_strings=OPEN_STRINGS, compass=COMPASS,
                        walk_grammar=WALK_GRAMMAR)


@functools.lru_cache(maxsize=None)
def grammar() -> WalkGrammar:
    return load_walk_grammar(slice_name=WALK_GRAMMAR)


def plan_rules(plan: FramePlan) -> tuple[tuple[BarRule, ...], list[dict[State, float]]]:
    """The placed plan's bar rules under its own conditioning, and the backward pass over them."""
    rules = bar_rules(plan=plan.walk, admits=plan.walk.admits, guarded=plan.walk.guarded)
    return rules, backward(rules=rules, grammar=grammar())


def forward(rules: tuple[BarRule, ...], beta: list[dict[State, float]],
            clean: Callable[[int, int], bool] | None = None) -> list[dict[State, int]]:
    """Per bar (index 0 is bar 1), how many walks reach each live state -- only through bars whose root
    `clean(bar, root)` passes, when it is given."""
    ok = clean or (lambda _bar, _root: True)
    start = start_state(rules=rules)
    counts: list[dict[State, int]] = [{start: 1} if start in beta[0] and ok(1, start[0]) else {}]
    for k in range(len(rules) - 1):
        reached: dict[State, int] = {}
        for state, n in counts[k].items():
            for root in rules[k + 1].roots:
                stepped = step(rule=rules[k], following=rules[k + 1], grammar=grammar(), state=state, root=root)
                if stepped is not None and stepped[1] in beta[k + 1] and ok(k + 2, root):
                    reached[stepped[1]] = reached.get(stepped[1], 0) + n
        counts.append(reached)
    return counts


def walks(counts: list[dict[State, int]]) -> int:
    return sum(counts[-1].values())


def ranks_clean(plan: FramePlan) -> Callable[[int, int], bool]:
    """Census assertion (b)'s test of one bar: every free rank of the passage covering it has a pitch."""
    def clean(bar: int, root: int) -> bool:
        covering = [p for p in plan.passages if p.first_bar <= bar <= p.last_bar]
        return all(ranks_hold(key=key_at(plan, bar), root=root, passage=p, bar=bar, floor=plan.compass[0],
                              apex=plan.apex) for p in covering)
    return clean


def key_at(plan: FramePlan, bar: int) -> str:
    return next(r.key for r in plan.walk.regions if r.first_bar <= bar <= r.last_bar)


def section_paths(rules: tuple[BarRule, ...], beta: list[dict[State, float]], counts: list[dict[State, int]],
                  first: int, last: int) -> set[tuple[int, ...]]:
    """Every root path bars `first`..`last` take on some walk."""
    found: set[tuple[int, ...]] = set()

    def extend(bar: int, state: State, path: tuple[int, ...]) -> None:
        if bar == last:
            found.add(path)
            return
        for root in rules[bar].roots:
            stepped = step(rule=rules[bar - 1], following=rules[bar], grammar=grammar(), state=state, root=root)
            if stepped is not None and stepped[1] in beta[bar]:
                extend(bar + 1, stepped[1], path + (root,))

    for state in counts[first - 1]:
        extend(first, state, (state[0],))
    return found
