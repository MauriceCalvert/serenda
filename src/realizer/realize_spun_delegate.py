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
-- which is what "whole-span" means and why the caller bypasses `emit_span`. Beside them it returns the
COMPANION STATE the span hands the next one (`realizer.companion_state`, prelude_voices.md S10 S1.5a), built
from the render's closes; the caller's companion seed reaches the family as the second voice's first `prev_pos`.

**The runner alone (prelude_voices.md S10 S1.4 B1).** A span whose planned texture seats its principal
TACET (a D.solo's non-runner, `SpanTexture.runner_alone`) is rendered here with NO second voice
(`render_spun_span(second_voice=None)`): its runner alone, never a family's pair rendered and then
dropped (S1.0 C7 to S1.4). The branch sits BEFORE the family table so that no second voice is ever built
-- the dialogue's lanes are read eagerly when its peer is bound (`spun_dialogue._walk_lanes`), and a T
walk's lane is no render's business. The runner's RAW figure reads nothing of the second voice, so it is
the paired render's. Its SPELLING is joint (`spell_lines` suppresses a raise where another line sounds the
natural in the same slot), so it is the paired render's only where no second voice sounds the natural of a
pitch class its slot raises: the dialogue's peer, the drone and the leaping bass exclude it
(`spun_peer`, `spun_support._ranked_support_positions`), pinned on a V/V -> V grid by spun_runner_alone_test;
a suspension's re-struck carried pitch does not, and there the runner alone keeps a raise the pair would
have suppressed -- the correct spelling, since a silent voice makes no false relation. The one family whose
FIGURE depends on its second voice, `spun_parallel` (it opens on the root for its shadow's sake), is
refused until its figure option is stated for a solo.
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
from realizer.companion_state import NONE, CompanionSeed, CompanionState, companion_after
from realizer.seam_carry import SeamCarry
from realizer.spun_dialogue import _render_spun_dialogue_span
from realizer.spun_gesture import _render_spun_gesture_span, render_spun_span
from realizer.spun_leapbass import _render_spun_leapbass_span
from realizer.spun_parallel import _render_spun_parallel_span
from realizer.spun_request import SpunSpanRender
from realizer.spun_suspension import _render_spun_suspension_span
from tracer import NULL_TRACER, Tracer

# The trace and range-guard label of a span rendered as its runner alone (a D.solo, S1.4 B1).
_RUNNER_ALONE_LABEL: str = "SpunRunnerAlone"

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
    carry: SeamCarry, seed: CompanionSeed, tracer: Tracer = NULL_TRACER,
) -> tuple[list[Note], CompanionState]:
    """Render one spin span through the spun engine, unchanged, and return its notes with the companion state it
    hands the next span (`realizer.companion_state.companion_after`).

    The family comes from the span itself (`device_isa` stamps it), so the VM dispatches the
    same surface the legacy route produced before T10 excised it -- the move was a change of
    OWNER, not of notes, which is what made it auditable against the T8 render. A span whose
    planned texture seats its principal TACET renders its runner alone (`_rendered`, S1.4 B1).
    *seed* is the principal's companion seed (prelude_voices.md S10 S1.5a): its position, None
    unless SEEDED, is the second voice's first `prev_pos`; a runner-alone span is never seeded.
    *carry* is REQUIRED (L031): the previous span's close as a spun span reads it
    (`realizer.seam_carry.spun_prior`, which `realize_span` applies) -- EMPTY at the piece's start
    and after a span with no spun cell (S10 S1.1b). A close from a span with no spun cell is
    REFUSED here, so a caller that skips `spun_prior` fails loudly instead of vetoing against a
    pedal span's lines.
    """
    assert carry.spun or not any(carry.voices), (
        f"the spun span at bar {spec.start_bar} was handed the close of a span with no spun cell: a spun span "
        f"reads only a spun close, anything else as EMPTY (prelude_voices.md S10 S1.1b) -- read the carry "
        f"through realizer.seam_carry.spun_prior, never hand it on raw")
    assert spec.texture is not None, (
        f"the spun span at bar {spec.start_bar} carries no planned texture: every span of a spun-path Form "
        f"is stamped by planner.texture_plan, and the render reads it to know whether the span's walk voice "
        f"sounds (a D.solo's is tacet, S1.4) -- fix the planner, never render untextured (L021)")
    family = spec.figure_family
    assert family in _SPUN_FAMILIES, (
        f"span at bar {spec.start_bar} was claimed as state_subject but its figure_family is "
        f"{family!r}, which is not a spun family (bound: {sorted(_SPUN_FAMILIES)}). "
        f"realize_plan.vm_figure_bars and realize_spun_delegate._SPUN_FAMILIES have drifted -- "
        f"they must name the same set, or the VM claims a span it cannot render."
    )
    assert not spec.texture.runner_alone or seed.decision == NONE, (
        f"the D.solo span at bar {spec.start_bar} was handed a companion seed ({seed.decision!r}): its principal is "
        f"T, and nothing threads into a T span (S1.4) -- companion_seed declines a runner-alone span first")
    render = _rendered(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid, tracer=tracer,
        carry=carry,
        runner_alone=spec.texture.runner_alone, seed_pos=seed.pos,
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
        for n in render.notes
    ], companion_after(spec=spec, render=render)


def _rendered(
    *, spec: FigurationSpec, scoring: Scoring, bar_length: Fraction, metre: tuple[int, int],
    harmonic_grid: HarmonicGrid, carry: SeamCarry, tracer: Tracer, runner_alone: bool, seed_pos: int | None,
) -> SpunSpanRender:
    """The span's render, before the key stamp: its family's pair, or -- *runner_alone*, where the texture seats
    the principal TACET (a D.solo, S1.4 B1) -- the runner alone, with no second voice built (module docstring).
    *seed_pos* is the second voice's companion seed (None there)."""
    if not runner_alone:
        return _SPUN_FAMILIES[spec.figure_family](
            spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
            harmonic_grid=harmonic_grid, seed_pos=seed_pos, tracer=tracer, carry=carry)
    assert spec.figure_family != FIGURE_FAMILY_PARALLEL, (
        f"the D.solo span at bar {spec.start_bar} is a {FIGURE_FAMILY_PARALLEL} span: a spun_parallel span opens "
        f"its figure on the root for its shadow's sake (spun_parallel._render_spun_parallel_span, #0329); the "
        f"runner-alone render opens it ordinarily -- state that family's figure option before a D.solo may draw "
        f"it (L021)")
    return render_spun_span(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre, harmonic_grid=harmonic_grid,
        second_voice=None, seed_pos=seed_pos, label=_RUNNER_ALONE_LABEL, tracer=tracer, carry=carry)
