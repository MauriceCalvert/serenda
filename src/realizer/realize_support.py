"""The STRUCK-SUPPORT span realizer (docs/Tier3_Design/toccata.md S6d.3, S6e): a running upper line over a support
that strikes its bass once per harmony slot, with INNER PARTS sounding as voices above it (S6e), all held to the next
strike. Every decision is the plan's (`FigurationSpec.support`, built at plan time by `planner.support_plan` and given
its inner parts by `composition_model.sectional_inner`); the render is `realizer.realize_support_inner`.

The two-part support -- a lone bass whose candidate chord members the render certified against the runner it planned
over them (S4, S6c.3) -- was deleted 2026-10-09: every sectional body requires inner parts (`sectional_chordal`), so no
piece reached it. A support span without inner parts is refused.
"""
from __future__ import annotations

from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_support import SupportPlan
from emission.emit import RawVoices
from realizer.realize_support_inner import realize_inner_support
from tracer import NULL_TRACER, Tracer


def realize_support(*, spec: FigurationSpec, grid: HarmonicGrid, scoring: Scoring, metre: tuple[int, int],
                    tracer: Tracer = NULL_TRACER) -> RawVoices:
    """Realize one struck-support span: the runner, the inner parts and the struck bass (module docstring)."""
    plan: SupportPlan | None = spec.support
    assert plan is not None and spec.lead_part is not None, (
        f"the struck-support span at bar {spec.start_bar} carries no SupportPlan or runner part: the sectional plan "
        f"stamps both")
    assert plan.inner, (
        f"the struck-support span at bar {spec.start_bar} ({plan.draw.witness}) has no inner parts: a support sounds "
        f"its inner parts as voices (S6e) -- bind a formation with parts between the lead and the bass")
    return realize_inner_support(spec=spec, grid=grid, scoring=scoring, metre=metre, tracer=tracer)
