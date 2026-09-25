"""What the model's architecture fixes, bar by bar, for the solo line's harmonic walk (S3a).

`docs/Tier3_Design/cello_prelude.md` S8.11. The walk (`solo_line_walk`) is a Markov chain over chord roots,
one per bar, CONDITIONED on the architecture; this module turns the plan (a `WalkPlan`) into that conditioning and
nothing else, so the sampler stays a pure draw. Every rule is one S8.11 verified on both models' hand
grids (a re-read retired with the model plans, `cello_prelude_passage.md` S7.10; `solo_line_walk_test`):

  * the roots each bar admits -- the anchors, `solo_line_walk_anchors`;
  * how a bar links to the next: a HOLD inside a static pedal, and a run of one class stops at two links,
    since four chords moving one way is a chain and the walk places no chain (the model plans' devices, which
    forced their own classes at their own bars, left with the weave, `cello_prelude_passage.md` S5.5);
  * a region's last bar: its V->I must already have sounded;
  * a GUARDED bar (a line engine's, `guarded`): a walk that entered the bar before it by a hold into a
    guarded bar may not hold again into it, so no guarded passage sounds one root three bars running. An
    engine passes the bars where two identical bars can only come from a hold (the passage engine's frame
    guards every `fall` bar but each passage's first, `solo_line_frame_walk.guarded_bars`,
    `docs/Tier3_Design/violin_prelude.md` S11.4; the engine composes every genre that names it with
    `line_engine:`).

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
    """One bar's conditioning. `link` is the bar line INTO THE NEXT BAR: None (the grammar draws it) or
    HOLD (a static pedal holds across it). `closes` marks a region's last bar, where its V->I must have
    sounded. `guard` marks a bar a second consecutive hold may not enter (the walk's `held`)."""
    key:    tuple[int, str]
    region: int
    closes: bool
    roots:  tuple[int, ...]
    link:   str | None
    guard:  bool


def bar_rules(*, plan: WalkPlan, admits: Mapping[int, frozenset[int]],
              guarded: frozenset[int]) -> tuple[BarRule, ...]:
    """The conditioning of every bar, in order (index 0 is bar 1). A line engine's own conditioning comes
    in 1-based: `admits` narrows the bars it names to the roots its surface can stand on there, and
    `guarded` are the bars a second consecutive hold may not enter."""
    assert all(type(bar) is int and 1 <= bar <= plan.bars for bar in guarded), (
        f"{plan.model}: `guarded` names bars {sorted(guarded)}, but the piece's bars are 1-{plan.bars}; "
        f"key it by 1-based bar")
    keys, regions = bar_keys(plan=plan)
    roots = admitted(plan=plan, keys=keys, regions=regions, admits=admits)
    links = _links(plan=plan)
    return tuple(BarRule(key=key, region=regions[i], closes=i + 1 == plan.regions[regions[i]].last_bar,
                         roots=roots[i], link=links.get(i + 1), guard=(i + 1) in guarded)
                 for i, key in enumerate(keys))


def _links(*, plan: WalkPlan) -> dict[int, str]:
    """Per bar line (keyed by the bar BEFORE it): HOLD across every line inside a static pedal."""
    return {line: HOLD for pedal in plan.pedals if not pedal.changes_harmony
            for line in range(pedal.first_bar, pedal.last_bar)}
