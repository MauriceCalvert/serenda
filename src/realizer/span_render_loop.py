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

**The solo drop.** A span whose START bar lies in ``solo_bars`` keeps only the voice carrying
its FIGURE (a `D.solo` block, #0359). The key is the start bar because `solo_bars` names whole
solo blocks, and a block is its spans: a span that merely OVERLAPS a solo bar is kept whole. A
Form with no solo device passes an empty set.

Nothing here draws (A005): the loop is a pure function of the plan it is handed. The model keeps
what is its own -- which bars are solo, and the trace tree built from the counts returned here.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import FigurationSpec, FormalPlan, Note, Scoring
from common.voice_layout import VoiceLayout, from_scoring
from realizer.realize_plan import ResolvedPlan
from realizer.realize_seam import SpanCarry, empty_carry
from realizer.realize_span import realize_span
from realizer.spun_carry import EMPTY_SPUN_CARRY, SpunCarry, next_spun_carry
from register.span_frame import span_roles
from tracer import Tracer


def solo_figure_voice(*, spec: FigurationSpec, scoring: Scoring) -> int:
    """The voice INDEX that survives *spec*'s solo bars: the one carrying the FIGURE.

    Read through ``span_roles`` rather than assumed, so it tracks the span's drawn ``lead_role``
    instead of restating it. A bass-led span puts the figure on the layout's bass seat and this
    returns that index; the retired literal ``0`` returned the register TOP, which is the WALK
    there -- keeping it would strand the accompaniment alone (#0359, the #0344 collapse in a new
    place)."""
    layout: VoiceLayout = from_scoring(scoring=scoring)
    return span_roles(spec=spec, layout=layout).fig_voice


def voice_counts(*, notes: list[Note], voice_count: int) -> tuple[int, ...]:
    """Per-voice note counts for the trace's realise leaf (index == voice)."""
    counts = [0] * voice_count
    for n in notes:
        if 0 <= n.voice < voice_count:
            counts[n.voice] += 1
    return tuple(counts)


def render_spans(
    *, plan: FormalPlan, resolved: ResolvedPlan, scoring: Scoring, bar_length: Fraction,
    metre: tuple[int, int], solo_bars: frozenset[int], tracer: Tracer,
) -> tuple[list[Note], dict[int, tuple[int, ...]]]:
    """Render every figuration span of *plan* in bar order; return the notes and, per span start
    bar, the per-voice note counts of what survived the solo drop.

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
        span_notes, carry = realize_span(
            spec=fg, resolved=resolved, scoring=scoring, bar_length=bar_length, metre=metre,
            harmonic_grid=plan.harmonic_grid, carry=carry, spun_carry=spun, tracer=tracer,
        )
        if fg.start_bar in solo_bars:
            span_notes = [n for n in span_notes
                          if n.voice == solo_figure_voice(spec=fg, scoring=scoring)]
        spun = next_spun_carry(notes=span_notes, spec=fg)
        notes.extend(span_notes)
        counts[fg.start_bar] = voice_counts(notes=span_notes, voice_count=plan.voice_count)
        tracer.trace_render_span(spec=fg, notes=span_notes, plan=plan)
    return notes, counts
