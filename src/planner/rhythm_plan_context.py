"""A bar context's multipliers applied to the piece's OWN drawn rates, then renormalised.

The multipliers are relative, never absolute: they scale the rates this piece drew for
itself (S6.6), so a piece whose upper-lead rate is already high does not get the corpus
mean handed back to it at the penultimate bar. Renormalising after the scale is what makes
setting a cell to 1.00 different from removing it -- the surviving cells redistribute
across it (S5.6).

**Caveat carried from the measurements:** these are multipliers pooled across movements.
How much the multiplier itself varies piece to piece is the same hierarchical question one
level down, and is unmeasured (S7.9 item 4).

Unwired, kept for its step (noted 2026-09-15): tests are the only callers. Its consumer is the
rhythm plan (`planner/rhythm_plan.py`, planner_authority step 5), not built, and `axes` needs the
`planner_axes` artefact that step 4 mines.
"""
from axis_draw.axis_artefact import PlannerAxes
from axis_draw.axis_resolve import DrawnRates
from common.constants import BAR_CONTEXTS


def contextual_rates(*, base: DrawnRates, context: str,
                     axes: PlannerAxes) -> DrawnRates:
    """*base* scaled by *context*'s row and renormalised to sum to 1.

    Arithmetic on three dimensionless probabilities: no unit is crossed, so L028 does not
    fire and no opt-out comment is needed.
    """
    assert context in BAR_CONTEXTS, (
        f"{context!r} is not a bar context; the legal set is {sorted(BAR_CONTEXTS)}. It "
        f"comes from close_context.resolve_bar_context and nowhere else")
    assert context in axes.context_multipliers, (
        f"{axes.slice_name} carries no multiplier row for {context!r}; its rows are "
        f"{sorted(axes.context_multipliers)}, and the artefact's rule 9 asserts they are "
        f"exactly {sorted(BAR_CONTEXTS)} -- so this artefact was not parsed")
    row = axes.context_multipliers[context]
    upper: float = base.upper * row.upper
    lower: float = base.lower * row.lower
    equal: float = base.equal * row.equal
    total: float = upper + lower + equal
    assert total > 0.0, (
        f"{context!r} scaled the drawn rates {base} to nothing; every multiplier is "
        f"positive and the rates sum to 1, so this is unreachable without a corrupt row")
    return DrawnRates(upper=upper / total, lower=lower / total, equal=equal / total)
