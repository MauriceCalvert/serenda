"""The shared span-render loop: a spun-path Form's figuration spans rendered in bar order through
the VM, threading the seam state between them (prelude_voices.md S4.7, S10 S1.0 C1).

Both spun-path Forms render their body HERE -- `device_schedule` (the prelude and the praeludium)
and `prelude_arch` -- so the per-span state they thread is one piece of code (A007, L017), where
it had been two copies of one loop. That state is the SEAM CARRY (`seam_carry.SeamCarry`, S10 S1.5b R0): every
span's close per voice index, built HERE (`span_close`) from the notes the span RENDERED -- the surface the checker
reads -- and handed to the next span. Only a PEDAL span reads it, to log its seam against a pedal close (finding
0177); a spun span is emitted from its line plan and reads nothing realised (docs/Tier3_Design/figure_memory.md S6).

Each span returns its emit (`spun_request.SpunEmit`): its notes and the S7.5 lines its line plan states. The loop
writes each line flat under the `L2s` tag, right after the render's own `L2s` line -- the arch's only route, since it
discards the tallies -- and keeps them on the span's tally, which the device tree prints as the realise leaf's
children (tree mode's only route; S6, A.0 R24).

**Solo presence.** A T seat is never rendered (prelude_voices.md S10 S1.4 B1): the texture planner seats a
`D.solo` span's non-runner T (`SpanTexture.tacet_parts`), keyed on the span's START bar (a span starting in a
`solo` owner turn, a block being its spans, so a span that merely OVERLAPS a solo bar sounds whole), and its
line plan holds no window for it, so the render sounds the runner alone (#0359). The loop ASSERTS that no rendered
note lies in a tacet voice; it drops nothing.

Nothing here draws (A005): the loop is a pure function of the plan it is handed. The model keeps
what is its own -- the trace tree built from the tallies returned here.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import FormalPlan, Note, Scoring
from realizer.realize_plan import ResolvedPlan
from realizer.realize_span import realize_span
from realizer.seam_carry import SeamCarry, empty_carry, span_close
from tracer import Tracer


# The flat tag of a span's line-plan lines (figure_memory.md S7.5): they follow the render's own `L2s` line.
_PLAN_LINE_TAG: str = "L2s"


@dataclass(frozen=True)
class SpanTally:
    """One span's line in the trace tree's realise leaf: its per-voice note counts (index == voice) and the S7.5
    lines its line plan states (`realizer.spun_plan_trace`; empty for a pedal span), which the leaf prints as its
    children -- tree mode's only route to them (figure_memory.md S6, A.0 R24)."""
    voices: tuple[int, ...]
    lines: tuple[str, ...]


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
) -> tuple[list[Note], dict[int, SpanTally]]:
    """Render every figuration span of *plan* in bar order; return the notes and, per span start
    bar, its tally (`SpanTally`): the per-voice note counts of what it rendered -- nothing in the voices
    its planned texture seats T (`tacet_parts`, asserted: a solo renders its runner alone) -- and the
    S7.5 lines its render emitted, each also traced flat under the `L2s` tag right after the render's own `L2s`
    line (figure_memory.md S6).

    Every span must be VM-eligible: `vm_figure_bars` claims the pedal family and the spun
    families, and a span outside them has no `SpanRecipe` and is REFUSED here -- never a silent
    fall-through (S3.1). The close is a `CadenceSpec`, not a `FigurationSpec`, so it never
    reaches this loop."""
    notes: list[Note] = []
    counts: dict[int, SpanTally] = {}
    carry: SeamCarry = empty_carry(voice_count=plan.voice_count)
    for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
        assert fg.start_bar in resolved.span_recipes, (
            f"the span at bar {fg.start_bar} (figure_family {fg.figure_family!r}) has no VM "
            f"SpanRecipe: every figuration span must be VM-eligible. vm_figure_bars claims the "
            f"pedal family and the spun families; a span outside them cannot render (the close is "
            f"a CadenceSpec, not a FigurationSpec, so it never reaches here).")
        assert fg.texture is not None, (
            f"the span at bar {fg.start_bar} carries no planned texture: every span of a spun-path Form "
            f"is stamped by planner.texture_plan, and the render reads its tacet seats")
        assert not fg.texture.sounding_secondaries, (
            f"the span at bar {fg.start_bar} seats sounding secondaries {sorted(fg.texture.sounding_secondaries)}: "
            f"secondaries are planned from T1 and rendered from S3a, so no render voices one yet (nvoice_parts.md, "
            f"the harvested S2.14)")
        emit = realize_span(
            spec=fg, resolved=resolved, scoring=scoring, bar_length=bar_length, metre=metre,
            harmonic_grid=plan.harmonic_grid, carry=carry, tracer=tracer,
        )
        span_notes: list[Note] = list(emit.notes)
        assert not {n.voice for n in span_notes} & fg.texture.tacet_parts, (
            f"the span at bar {fg.start_bar} rendered notes in voices "
            f"{sorted({n.voice for n in span_notes} & fg.texture.tacet_parts)} its texture seats T: a T seat is never "
            f"rendered -- a solo renders its runner alone (realizer.realize_spun_delegate), never render-and-drop "
            f"(prelude_voices.md S10 S1.4)")
        # The line plan's lines, flat (the arch's only route: it discards the tallies) and on the tally (the tree's).
        for line in emit.lines:
            tracer.trace_decision(f"{_PLAN_LINE_TAG} {line}")
        carry = span_close(notes=span_notes, spec=fg, voice_count=plan.voice_count)
        notes.extend(span_notes)
        counts[fg.start_bar] = SpanTally(voices=voice_counts(notes=span_notes, voice_count=plan.voice_count),
                                         lines=emit.lines)
        tracer.trace_render_span(spec=fg, notes=span_notes, plan=plan)
    return notes, counts
