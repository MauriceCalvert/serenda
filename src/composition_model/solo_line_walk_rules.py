"""What the model's architecture fixes, bar by bar, for the solo line's harmonic walk (S3a).

`docs/Tier3_Design/cello_prelude.md` S8.11. The walk (`solo_line_walk`) is a Markov chain over chord roots,
one per bar, CONDITIONED on the architecture; this module turns the plan (a `WalkPlan`) into that conditioning and
nothing else, so the sampler stays a pure draw. Every rule is one S8.11 verified on both models' hand
grids (a re-read retired with the model plans, `cello_prelude_passage.md` S7.10; `solo_line_walk_test`):

  * the roots each bar admits -- the anchors, `solo_line_walk_anchors`;
  * how a bar links to the next: a HOLD inside a static pedal and between a device's chords, the device's
    own class into each of its chords, never a hold into a device's first chord and never a chain's own
    class there (the chain would grow past the model's), and inside a device no cap on a run of one
    class -- everywhere else a run of one class stops at two links, since four chords moving one way is a
    chain and only the model places chains;
  * a region's last bar: its V->I must already have sounded;
  * a GUARDED bar (a line engine's, `guarded`): a walk that entered the bar before it by a hold into a
    guarded bar may not hold again into it, so no guarded passage sounds one root three bars running. An
    engine passes the bars where two identical bars can only come from a hold (the passage engine's frame
    guards every `fall` bar but each passage's first, `solo_line_frame_walk.guarded_bars`,
    `docs/Tier3_Design/violin_prelude.md` S11.4; the engine composes every genre that names it with
    `line_engine:`); the weave passes none.

`WalkPlan` is exactly the fields the walk chain reads, so any plan type carrying them can walk.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from common.domain import WalkPlan
from composition_model.solo_line_walk_anchors import NUMERALS, admitted, bar_keys, token

__all__ = ["HOLD", "NUMERALS", "BarRule", "bar_rules", "token"]

HOLD = "hold"


@dataclass(frozen=True)
class BarRule:
    """One bar's conditioning. `link` is the bar line INTO THE NEXT BAR: None (the grammar draws it),
    HOLD, or a forced link class; `refused` are what a free link there must not be; `in_device` lifts
    the run cap on it. `closes` marks a region's last bar, where its V->I must have sounded. `guard`
    marks a bar a second consecutive hold may not enter (the walk's `held`)."""
    key:       tuple[int, str]
    region:    int
    closes:    bool
    roots:     tuple[int, ...]
    link:      str | None
    refused:   frozenset[str]
    in_device: bool
    guard:     bool


def bar_rules(*, plan: WalkPlan, admits: Mapping[int, frozenset[int]],
              guarded: frozenset[int]) -> tuple[BarRule, ...]:
    """The conditioning of every bar, in order (index 0 is bar 1). A line engine's own conditioning comes
    in 1-based: `admits` narrows the bars it names to the roots its surface can stand on there, and
    `guarded` are the bars a second consecutive hold may not enter. The cello's weave passes neither."""
    assert all(type(bar) is int and 1 <= bar <= plan.bars for bar in guarded), (
        f"{plan.model}: `guarded` names bars {sorted(guarded)}, but the piece's bars are 1-{plan.bars}; "
        f"key it by 1-based bar")
    keys, regions = bar_keys(plan=plan)
    roots = admitted(plan=plan, keys=keys, regions=regions, admits=admits)
    links, refused, inside = _links(plan=plan)
    rules = []
    for i, key in enumerate(keys):
        closes = i + 1 == plan.regions[regions[i]].last_bar
        rules.append(BarRule(key=key, region=regions[i], closes=closes, roots=roots[i], link=links.get(i + 1),
                             refused=frozenset(refused.get(i + 1, ())), in_device=(i + 1) in inside,
                             guard=(i + 1) in guarded))
        assert rules[-1].link not in rules[-1].refused, (
            f"{plan.model}: bar line {i + 1}|{i + 2} is forced to {rules[-1].link}, which a device refuses there")
    return tuple(rules)


def _links(*, plan: WalkPlan) -> tuple[dict[int, str], dict[int, set[str]], set[int]]:
    """Per bar line (keyed by the bar BEFORE it): the forced link, the refused ones, and whether it lies
    inside a device. Two rules forcing one line differently are a model that contradicts itself."""
    links: dict[int, str] = {}
    refused: dict[int, set[str]] = {}
    inside: set[int] = set()

    def force(line: int, value: str) -> None:
        assert links.get(line, value) == value, (
            f"{plan.model}: bar line {line}|{line + 1} is forced to {links[line]} and to {value}")
        links[line] = value

    for pedal in (p for p in plan.pedals if not p.changes_harmony):
        for line in range(pedal.first_bar, pedal.last_bar):
            force(line, HOLD)
    for device in plan.devices:
        inside.update(range(device.first_bar, device.last_bar))
        for n, (here, there) in enumerate(zip(device.positions, device.positions[1:])):
            for line in range(here, there - 1):
                force(line, HOLD)
            force(there - 1, device.link_class(n))
        if device.first_bar > 1:
            barred = {HOLD} | ({device.classes[0]} if device.kind == "chain" else set())
            refused.setdefault(device.first_bar - 1, set()).update(barred)
    return links, refused, inside
