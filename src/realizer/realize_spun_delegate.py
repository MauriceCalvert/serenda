"""`state_subject`: the VM's whole-span delegation to the spun render (T9, S5.6, D2).

The VM claims the BODY at T9, and `recipe_driven_realizer.md` S5.6 is deliberate about what that means: a uniform
`F.subject` span **delegates whole** to the spun render, so the VM owns the DISPATCH and the spun engine keeps the
note-making. Since figure memory (docs/Tier3_Design/figure_memory.md S6) that note-making happens at PLAN time: fill
1 plans the runner and fill 2 the principal into the line-plan door, and the render EMITS the door
(`spun_gesture.render_spun_span`). Every family and the runner alone (a D.solo, whose principal is TACET and holds
no window, S1.4 B1) are therefore one call; the family only names the span's `L2s` label.

**Why this module exists rather than inline in `realize_span`:** it is the realizer's one edge onto the spun render,
and the label table's key set is asserted equal to SPUN_FIGURE_FAMILIES -- the set `realize_plan.vm_figure_bars`
claims -- so the VM never claims a span it cannot name.

The delegate returns SPELLED `Note`s, not `RawNote`s -- the spun render runs its own emit tail -- which is what
"whole-span" means and why the caller bypasses `emit_span`. Beside them it returns the render's S7.5 trace lines.
"""
from __future__ import annotations

from dataclasses import replace

from common.constants_figuration import FIGURE_FAMILY_CORUN
from common.constants import (
    FIGURE_FAMILY_DIALOGUE,
    FIGURE_FAMILY_GESTURE,
    FIGURE_FAMILY_LEAPBASS,
    FIGURE_FAMILY_PARALLEL,
    FIGURE_FAMILY_SUSPENSION,
    SPUN_FIGURE_FAMILIES,
)
from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from realizer.spun_gesture import render_spun_span
from realizer.spun_request import SpunEmit
from tracer import NULL_TRACER, Tracer

# The trace and range-guard label of a span rendered as its runner alone (a D.solo, S1.4 B1).
_RUNNER_ALONE_LABEL: str = "SpunRunnerAlone"
# Each family's own `L2s` label (figure_memory.md S6).
_LABELS: dict[str, str] = {
    FIGURE_FAMILY_GESTURE: "SpunGesture",
    FIGURE_FAMILY_DIALOGUE: "SpunDialogue",
    FIGURE_FAMILY_PARALLEL: "SpunParallel",
    FIGURE_FAMILY_SUSPENSION: "SpunSuspension",
    FIGURE_FAMILY_LEAPBASS: "SpunLeapbass",
    FIGURE_FAMILY_CORUN: "SpunCoRun",
}
assert set(_LABELS) == SPUN_FIGURE_FAMILIES, (
    f"the spun labels name {sorted(_LABELS)} but the VM claims {sorted(SPUN_FIGURE_FAMILIES)}: label every family, "
    f"so the VM never claims a span it cannot render")


def spun_span_notes(
    *, spec: FigurationSpec, scoring: Scoring, metre: tuple[int, int], harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> SpunEmit:
    """Emit one spin span from its line plan (`spun_gesture.render_spun_span`) under its family's label -- or the
    runner-alone label where its planned texture seats the principal TACET -- with the key stamped on its notes.

    The family comes from the span itself (`device_isa` stamps it), so the VM dispatches the surface the plan holds."""
    assert spec.texture is not None, (
        f"the spun span at bar {spec.start_bar} carries no planned texture: every span of a spun-path Form "
        f"is stamped by planner.texture_plan, and the render reads it to know whether the span's walk voice "
        f"sounds (a D.solo's is tacet, S1.4) -- fix the planner, never render untextured (L021)")
    family = spec.figure_family
    assert family in _LABELS, (
        f"span at bar {spec.start_bar} was claimed as state_subject but its figure_family is "
        f"{family!r}, which is not a spun family (labelled: {sorted(_LABELS)}). "
        f"realize_plan.vm_figure_bars and realize_spun_delegate._LABELS have drifted -- "
        f"they must name the same set, or the VM claims a span it cannot render.")
    emit = render_spun_span(
        spec=spec, scoring=scoring, metre=metre, harmonic_grid=harmonic_grid, tracer=tracer,
        label=_RUNNER_ALONE_LABEL if spec.texture.runner_alone else _LABELS[family])
    return SpunEmit(notes=_keyed(spec=spec, notes=emit.notes), lines=emit.lines)


def _keyed(*, spec: FigurationSpec, notes: tuple[Note, ...]) -> tuple[Note, ...]:
    """*notes* with the KEY each degree is expressed in -- this span's from_key -- stamped, exactly as the deleted
    `render_figuration` did after the same dispatch. The spun render does NOT stamp it itself, so a delegate that
    skipped this tail would hand the speller unkeyed notes and every seed would die at engrave (finding 0179; the
    identical shape as T0's surprise 2, where the VM's own emit tail did not stamp it either). A note already keyed
    (a per-note tonicisation) is left as it was set."""
    return tuple(n if n.local_key is not None else replace(n, local_key=spec.from_key) for n in notes)
