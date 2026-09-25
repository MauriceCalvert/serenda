"""The solo line's HARMONIC WALK (S3a): one chord root per bar, drawn from Bach's grammar CONDITIONED on the
model's architecture (`docs/Tier3_Design/cello_prelude.md` S8.11).

The grammar is the hand grid's own: how often a degree moves to each other degree (the family transition
counts, major and minor regions apart) and how often it is held across a free bar line (the census's
downbeat holds). The architecture is `solo_line_walk_rules`: the anchors, the static pedals' holds, the run
cap, the pivots and every region's V->I.

The draw is EXACT conditioned sampling. A backward pass gives, for every bar and walk state, the weight of
every way of finishing the piece that honours every rule after it; the forward draw then takes each next
chord in proportion to its grammar weight times that weight. So every anchor holds on every draw, and the
free bars follow the grammar exactly as far as the anchors let them -- never a draw that is patched, never
a retry. A state is the root, whether the region's V->I has sounded, the last link's class and how long its
run is (a hold is no link: it keeps both), and whether the bar was entered by a hold into a GUARDED bar
(`held`): a second such hold is refused, so no guarded passage sounds one root three bars running. A move
clears `held`. Where nothing is guarded it is never set, and every held state weighs exactly what its
unheld twin does -- so a plan with no guard draws what it drew before the flag existed. A hold into a guarded
bar on a root the bar names `unheld` is refused outright; it reads the next bar's rule, so the state is
unchanged, and where nothing is unheld every walk is the one drawn before `unheld` existed. A weight is
rescaled bar by bar; only its ratios matter.

A line engine may condition the walk further: `admits` narrows the bars it names to the roots its surface
can stand on, `guarded` names the bars the guard watches, and `unheld` the roots no hold may enter a guarded
bar on (`solo_line_walk_rules`).
"""
from __future__ import annotations

import functools
from collections.abc import Mapping
from itertools import product

from common.domain import WalkPlan
from composition_model.solo_line_draw import pick
from composition_model.solo_line_walk_grammar import WalkGrammar
from composition_model.solo_line_walk_rules import HOLD, NUMERALS, BarRule, bar_rules, token
from rng import RngSource
from theory.root_motion import LINK_CLASSES, TRITONE, link_class

_RUN_CAP = 2            # links of one class: four chords one way is a chain, and the walk places none (S8.11)
_RUN_PAST = 3           # a run is only ever compared with the cap, so every length past it is one state
_CLASSES: tuple[str | None, ...] = (None,) + LINK_CLASSES + (TRITONE,)
_DOMINANT, _TONIC = "V", "I"

State = tuple[int, bool, "str | None", int, bool]     # root, heard, last class, run, held


def draw_walk(*, plan: WalkPlan, grammar: WalkGrammar, rng: RngSource, admits: Mapping[int, frozenset[int]],
              guarded: frozenset[int], unheld: Mapping[int, frozenset[int]]) -> tuple[int, ...]:
    """One degree (1-7) per bar, each in its own bar's key: the piece's harmonic walk, under a line engine's
    own `admits`, `guarded` and `unheld` (1-based bars; `bar_rules`)."""
    rules = bar_rules(plan=plan, admits=admits, guarded=guarded, unheld=unheld)
    roots = walk_roots(rules=rules, grammar=grammar, beta=backward(rules=rules, grammar=grammar), rng=rng)
    return tuple(NUMERALS.index(token(root=root, key=rule.key)) + 1 for root, rule in zip(roots, rules))


def walk_roots(*, rules: tuple[BarRule, ...], grammar: WalkGrammar, beta: list[dict[State, float]],
               rng: RngSource) -> list[int]:
    """One root (pitch class) per bar, drawn forward through the backward weights `beta`."""
    start = start_state(rules=rules)
    assert start in beta[0], (
        f"no walk honours every anchor from bar 1 -- the architecture cannot be realised "
        f"with this grammar. {_dead(rules=rules, beta=beta)}")
    roots = [start[0]]
    state = start
    for bar in range(len(rules) - 1):
        state = _choose(rules=rules, grammar=grammar, beta=beta, bar=bar, state=state, rng=rng)
        roots.append(state[0])
    return roots


def start_state(*, rules: tuple[BarRule, ...]) -> State:
    """The state every walk opens in: bar 1's one admitted root, nothing heard, no link yet, no hold. A plan
    walks exactly when the backward pass leaves this state live (`backward(...)[0]`)."""
    return (rules[0].roots[0], False, None, 0, False)


def _dead(*, rules: tuple[BarRule, ...], beta: list[dict[State, float]]) -> str:
    """WHERE the backward pass ran out of live states, and what that bar was asked to be.

    Without this the refusal names no bar and no rule, so a reader cannot tell a static pedal holding
    across a bar the anchors move from a two-bar key region with no room for its own V->I. L021 asks a
    refusal to say what failed and where the fix is; this is that half."""
    empty = [bar for bar, live in enumerate(beta) if not live]
    if not empty:
        return (f"every bar has a live state, so the architecture fails at its START: bar 1 admits "
                f"only root {rules[0].roots[0]} and no walk leaves it")
    # The empty entries are a PREFIX -- a bar no walk can finish from leaves the bar before it none
    # either -- so the DEEPEST one is the cause and every earlier one is that cause propagating back.
    rule = rules[empty[-1]]
    return (f"Bar {empty[-1] + 1} is the deepest bar no walk can finish from. It admits roots "
            f"{rule.roots} in key {rule.key}, "
            f"its link out is {rule.link!r}"
            + (", it is a key region's LAST bar so that region's own V->I must have sounded by it"
               if rule.closes else "")
            + (", and it is guarded: no second consecutive hold enters it" if rule.guard else "")
            + (f", and no hold enters it on roots {sorted(rule.unheld)}" if rule.unheld else "")
            + f". The key regions open at bars {_region_firsts(rules)}.")


def _region_firsts(rules: tuple[BarRule, ...]) -> list[int]:
    """The 1-based first bar of each key region, as the walk's own conditioning sees them."""
    return [index + 1 for index, rule in enumerate(rules)
            if index == 0 or rules[index - 1].region != rule.region]


def backward(*, rules: tuple[BarRule, ...], grammar: WalkGrammar) -> list[dict[State, float]]:
    """For every bar, the (rescaled) weight of finishing the piece from each live state."""
    beta: list[dict[State, float]] = [{} for _ in rules]
    beta[-1] = {s: 1.0 for s in _states(rules[-1]) if _alive(rules[-1], s)}
    for bar in range(len(rules) - 2, -1, -1):
        found: dict[State, float] = {}
        for state in (s for s in _states(rules[bar]) if _alive(rules[bar], s)):
            total = sum(w * beta[bar + 1].get(s2, 0.0)
                        for w, s2 in _successors(rules=rules, grammar=grammar, bar=bar, state=state))
            if total > 0:
                found[state] = total
        top = max(found.values(), default=1.0)
        beta[bar] = {s: v / top for s, v in found.items()}
    return beta


def _choose(*, rules: tuple[BarRule, ...], grammar: WalkGrammar, beta: list[dict[State, float]],
            bar: int, state: State, rng: RngSource) -> State:
    """The next state, in proportion to its grammar weight times the weight of finishing from it."""
    options = [(w * beta[bar + 1][s2], s2) for w, s2 in _successors(rules=rules, grammar=grammar, bar=bar, state=state)
               if s2 in beta[bar + 1]]
    assert options, f"bar {bar + 2}: nothing continues a live walk; the backward pass and the draw disagree"
    return pick(options=options, rng=rng)


def _states(rule: BarRule) -> list[State]:
    return list(product(rule.roots, (False, True), _CLASSES, range(_RUN_PAST + 1), (False, True)))


def _alive(rule: BarRule, state: State) -> bool:
    """A region's last bar is only reached once its V->I has sounded."""
    return state[1] or not rule.closes


def _successors(*, rules: tuple[BarRule, ...], grammar: WalkGrammar, bar: int,
                state: State) -> list[tuple[float, State]]:
    out = []
    for root in rules[bar + 1].roots:
        stepped = step(rule=rules[bar], following=rules[bar + 1], grammar=grammar, state=state, root=root)
        if stepped is not None:
            out.append(stepped)
    return out


def step(*, rule: BarRule, following: BarRule, grammar: WalkGrammar, state: State,
         root: int) -> tuple[float, State] | None:
    """The weight and the next state of moving from `state` at one bar to `root` at the next, or None
    when a rule forbids it. Read the leaving chord in its key and the arriving one in its own, as the
    mined table counts a move across a region seam. A forced HOLD (a static pedal) admits no move. A hold
    into a guarded bar sets `held`; a second one while it is set is refused (the guard), and a move clears
    it. A hold into a bar on a root that bar names `unheld` is refused."""
    here, heard, last, run, held = state
    heard = heard and following.region == rule.region
    mode, leaving = rule.key[1], _token(here, rule.key)
    if root == here:
        weight = grammar.hold(mode, leaving) if rule.link is None else 1.0
        return (weight, (root, heard, last, run, following.guard)) if (
            weight > 0 and not (held and following.guard) and root not in following.unheld) else None
    if rule.link == HOLD:
        return None
    cls = _link(here, rule.key, root, following.key)
    run = min(run + 1, _RUN_PAST) if cls == last else 1
    if run > _RUN_CAP:
        return None
    arriving = _token(root, following.key)
    weight = (1.0 - grammar.hold(mode, leaving)) * grammar.move(mode, leaving, arriving)
    cadence = leaving == _DOMINANT and arriving == _TONIC and following.region == rule.region
    return (weight, (root, heard or cadence, cls, run, False)) if weight > 0 else None


@functools.lru_cache(maxsize=None)
def _token(root: int, key: tuple[int, str]) -> str:
    found = token(root=root, key=key)
    assert found is not None, f"root {root} is not on the natural scale of {key}; bar_rules admits no such root"
    return found


@functools.lru_cache(maxsize=None)
def _link(root_a: int, key_a: tuple[int, str], root_b: int, key_b: tuple[int, str]) -> str:
    return link_class(root_a=root_a, key_a=key_a, root_b=root_b, key_b=key_b)
