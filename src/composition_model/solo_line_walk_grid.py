"""The solo line's voice and the grid its harmonic walk carries.

`plan_spans` and `walk_grid` belong to the walk chain (`docs/Tier3_Design/cello_prelude.md` S8.11-S8.12, the
walk both preludes run) and read their plan as a `WalkPlan`, so any plan type the walk reads builds a grid: the
passage engine's frame is the one that does (`solo_line_passage_engine`). The module was `solo_line_plan`: the
model files it once listed, and R4's one-model draw, left with the weave, and the module took the name of what
it builds (`docs/Tier3_Design/cello_prelude_passage.md` S5.5, S7.11 commit 9).
"""
from __future__ import annotations

from common.domain import CadenceSpec, FigurationSpec, HarmonicGrid, WalkPlan
from composition_model.solo_line_walk_anchors import bar_keys
from planner.harmonic_planner import plan_harmonic_grid
from tracer import NULL_TRACER, Tracer

SOLO_VOICE = 0                  # the one voice a solo line writes


def plan_spans(*, plan: WalkPlan) -> tuple[tuple[int, int, str, str], ...]:
    """The figuration spans as `(first bar, last bar, key, phase)`: one per phase, split where a key
    region begins inside it, because a span's key is constant (FigurationSpec.from_key). Each span's key is
    its first bar's region's, read off the one bar -> region lookup (`bar_keys`, A007)."""
    starts = sorted(r.first_bar for r in plan.regions)
    _keys, regions = bar_keys(plan=plan)
    out: list[tuple[int, int, str, str]] = []
    for phase in plan.phases:
        cuts = [phase.first_bar] + [b for b in starts if phase.first_bar < b <= phase.last_bar]
        for first, following in zip(cuts, cuts[1:] + [phase.last_bar + 1]):
            out.append((first, following - 1, plan.regions[regions[first - 1]].key, phase.name))
    return tuple(out)


def walk_grid(
    *, plan: WalkPlan, walk: tuple[int, ...], secondaries: dict[int, tuple[str, str]],
    key_journey: list[tuple[int, str]], cadences: list[CadenceSpec], tracer: Tracer = NULL_TRACER,
) -> tuple[list[FigurationSpec], HarmonicGrid]:
    """The figuration spans carrying the walk -- one per `plan_spans` span, as degrees of its own key --
    and the harmonic grid they build with the applied dominants (S8.11, S8.12)."""
    figurations = [FigurationSpec(start_bar=first, bars=last - first + 1, from_key=key, lead_voice=SOLO_VOICE,
                                  progression=walk[first - 1:last]) for first, last, key, _phase in plan_spans(plan=plan)]
    return figurations, plan_harmonic_grid(
        key_journey=key_journey, cadences=cadences, entries=[], episodes=[], total_bars=plan.bars,
        metre=plan.metre, figurations=figurations, tracer=tracer, secondaries=secondaries)
