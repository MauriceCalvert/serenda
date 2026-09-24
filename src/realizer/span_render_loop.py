"""The shared span-render loop: a spun-path Form's figuration spans rendered in bar order through
the VM, threading the seam state between them (prelude_voices.md S4.7, S10 S1.0 C1).

Both spun-path Forms render their body HERE -- `device_schedule` (the prelude and the toccata)
and `prelude_arch` -- so the per-span state they thread is one piece of code (A007, L017), where
it had been two copies of one loop. That state is:

- the VM SEAM carry (`realize_seam.SpanCarry`), returned by `realize_span`, which hands it back
  empty after a spun span (the spun family renders the whole span itself);
- the SPUN carry (`spun_carry.SpunCarry`): the previous span's closing notes per voice, so a
  spun span's opening bar is parallel-vetoed against what actually sounded (finding 0177). It is
  taken AFTER the solo drop, so it carries the surface the checker reads.

The per-span `prev` reset is not threaded here: it lives inside the spun family.

**The solo drop.** A span keeps only the voices its planned texture does not mark
`dropped_after_render` (`SpanTexture.dropped_voices`): the texture planner marks a `D.solo` span's
non-runner, keyed on the span's START bar (a span starting in a `solo` owner turn, a block being its
spans, so a span that merely OVERLAPS a solo bar is kept whole), and the runner carries the FIGURE
whichever register leads (#0359). Since S1.0 C7 the loop READS the mark; it decides nothing.

Nothing here draws (A005): the loop is a pure function of the plan it is handed. The model keeps
what is its own -- the trace tree built from the counts returned here.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import FormalPlan, Note, Scoring
from realizer.realize_plan import ResolvedPlan
from realizer.realize_seam import SpanCarry, empty_carry
from realizer.realize_span import realize_span
from realizer.spun_carry import EMPTY_SPUN_CARRY, SpunCarry, next_spun_carry
from tracer import Tracer


def voice_counts(*, notes: list[Note], voice_count: int) -> tuple[int, ...]:
    """Per-voice note counts for the trace's realise leaf (index == voice)."""
    counts = [0] * voice_count
    for n in notes:
        if 0 <= n.voice < voice_count:
            counts[n.voice] += 1
    return tuple(counts)


def render_spans(
    *, plan: FormalPlan, resolved: ResolvedPlan, scoring: Scoring, bar_length: Fraction,
    metre: tuple[int, int], tracer: Tracer,
) -> tuple[list[Note], dict[int, tuple[int, ...]]]:
    """Render every figuration span of *plan* in bar order; return the notes and, per span start
    bar, the per-voice note counts of what survived the solo drop (the voices each span's planned
    texture marks `dropped_after_render`).

    Every span must be VM-eligible: `vm_figure_bars` claims the pedal family and the spun
    families, and a span outside them has no `SpanRecipe` and is REFUSED here -- never a silent
    fall-through (S3.1). The close is a `CadenceSpec`, not a `FigurationSpec`, so it never
    reaches this loop."""
    notes: list[Note] = []
    counts: dict[int, tuple[int, ...]] = {}
    carry: SpanCarry = empty_carry()
    spun: SpunCarry = EMPTY_SPUN_CARRY
    for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
        assert fg.start_bar in resolved.span_recipes, (
            f"the span at bar {fg.start_bar} (figure_family {fg.figure_family!r}) has no VM "
            f"SpanRecipe: every figuration span must be VM-eligible. vm_figure_bars claims the "
            f"pedal family and the spun families; a span outside them cannot render (the close is "
            f"a CadenceSpec, not a FigurationSpec, so it never reaches here).")
        assert fg.texture is not None, (
            f"the span at bar {fg.start_bar} carries no planned texture: every span of a spun-path Form "
            f"is stamped by planner.texture_plan, and the solo drop reads it")
        span_notes, carry = realize_span(
            spec=fg, resolved=resolved, scoring=scoring, bar_length=bar_length, metre=metre,
            harmonic_grid=plan.harmonic_grid, carry=carry, spun_carry=spun, tracer=tracer,
        )
        dropped: frozenset[int] = fg.texture.dropped_voices
        span_notes = [n for n in span_notes if n.voice not in dropped]
        spun = next_spun_carry(notes=span_notes, spec=fg)
        notes.extend(span_notes)
        counts[fg.start_bar] = voice_counts(notes=span_notes, voice_count=plan.voice_count)
        tracer.trace_render_span(spec=fg, notes=span_notes, plan=plan)
    return notes, counts
