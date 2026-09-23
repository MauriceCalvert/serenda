"""`state_subject`: the VM's whole-span delegation to the spun engine (T9, S5.6, D2).

The VM claims the BODY at T9, and `recipe_driven_realizer.md` S5.6 is deliberate about what
that means: a uniform `F.subject` span **delegates whole** to `render_spun_span`, because the
ear tuning that makes it work -- born-in-compass bar seating, the bar-parity rotation arch,
the bass-led support lift, the rosalia agogic lean -- is module-private to the spun stack.
**D2 rules that stack MOVES INTACT and is never re-derived**, so the VM owns the DISPATCH and
the spun engine keeps the note-making.

Re-realising the cell inside the VM is the S5.1 fork's option (b), and it risks the one
surface the operator has approved by ear. It is not taken here.

**Why this module exists rather than inline in `realize_span`:** it is the realizer's one edge
onto the spun family renderers. The dispatch table first lived in the `figuration_renderer`
facade, which `realize_span` could not import without depending on the package T10 was to
delete; T10 deleted the facade and moved the table here (`_SPUN_FAMILIES` below), so the edge
stays named and isolated to one function.

The delegate returns SPELLED `Note`s, not `RawNote`s -- the spun engine runs its own emit tail
-- which is what "whole-span" means and why the caller bypasses `emit_span`.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.constants import (
    FIGURE_FAMILY_DIALOGUE,
    FIGURE_FAMILY_GESTURE,
    FIGURE_FAMILY_LEAPBASS,
    FIGURE_FAMILY_PARALLEL,
    FIGURE_FAMILY_SUSPENSION,
    SPUN_FIGURE_FAMILIES,
)
from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from realizer.spun_carry import EMPTY_SPUN_CARRY, SpunCarry
from realizer.spun_dialogue import _render_spun_dialogue_span
from realizer.spun_gesture import _render_spun_gesture_span
from realizer.spun_leapbass import _render_spun_leapbass_span
from realizer.spun_parallel import _render_spun_parallel_span
from realizer.spun_suspension import _render_spun_suspension_span
from tracer import NULL_TRACER, Tracer

# The spin-family dispatch (relocated from the deleted `figuration_renderer` facade at T10). Each
# spun renderer already lives in `src/realizer/` (T8), so the table is the realizer's own now and
# Its key set must be exactly SPUN_FIGURE_FAMILIES, the set `realize_plan.vm_figure_bars` claims (asserted).
_SPUN_FAMILIES = {
    FIGURE_FAMILY_GESTURE: _render_spun_gesture_span,
    FIGURE_FAMILY_DIALOGUE: _render_spun_dialogue_span,
    FIGURE_FAMILY_PARALLEL: _render_spun_parallel_span,
    FIGURE_FAMILY_SUSPENSION: _render_spun_suspension_span,
    FIGURE_FAMILY_LEAPBASS: _render_spun_leapbass_span,
}
assert set(_SPUN_FAMILIES) == SPUN_FIGURE_FAMILIES, (
    f"the spun dispatch binds {sorted(_SPUN_FAMILIES)} but the VM claims {sorted(SPUN_FIGURE_FAMILIES)}: "
    f"add the renderer (or the family) so the VM never claims a span it cannot render")


def spun_span_notes(
    *, spec: FigurationSpec, scoring: Scoring, bar_length: Fraction,
    metre: tuple[int, int], harmonic_grid: HarmonicGrid,
    spun_carry: "SpunCarry | None", tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """Render one spin span through the spun engine, unchanged.

    The family comes from the span itself (`device_isa` stamps it), so the VM dispatches the
    same surface the legacy route produced before T10 excised it -- the move was a change of
    OWNER, not of notes, which is what made it auditable against the T8 render.
    """
    family = spec.figure_family
    assert family in _SPUN_FAMILIES, (
        f"span at bar {spec.start_bar} was claimed as state_subject but its figure_family is "
        f"{family!r}, which is not a spun family (bound: {sorted(_SPUN_FAMILIES)}). "
        f"realize_plan.vm_figure_bars and realize_spun_delegate._SPUN_FAMILIES have drifted -- "
        f"they must name the same set, or the VM claims a span it cannot render."
    )
    notes = _SPUN_FAMILIES[family](
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid, tracer=tracer,
        spun_carry=spun_carry if spun_carry is not None else EMPTY_SPUN_CARRY,
    )
    # Stamp the KEY each degree is expressed in -- this span's from_key -- exactly as the
    # deleted `render_figuration` did after the same dispatch. The spun families do NOT stamp it
    # themselves, so a delegate that skipped this tail would hand the speller unkeyed notes
    # and every seed would die at engrave (finding 0179; the identical shape as T0's surprise
    # 2, where the VM's own emit tail did not stamp it either).
    #
    # A note a family already keyed (a per-note tonicisation) is left as it set it.
    return [
        n if n.local_key is not None else replace(n, local_key=spec.from_key)
        for n in notes
    ]
