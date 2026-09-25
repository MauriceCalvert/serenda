"""The shared span-render loop: a spun-path Form's figuration spans rendered in bar order through
the VM, threading the seam state between them (prelude_voices.md S4.7, S10 S1.0 C1).

Both spun-path Forms render their body HERE -- `device_schedule` (the prelude and the toccata)
and `prelude_arch` -- so the per-span state they thread is one piece of code (A007, L017), where
it had been two copies of one loop. That state is three seam states:

- the VM SEAM carry (`realize_seam.SpanCarry`), returned by `realize_span`, which hands it back
  empty after a spun span (the spun family renders the whole span itself);
- the SPUN carry (`spun_carry.SpunCarry`): the previous span's closing notes per voice, so a
  spun span's opening bar is parallel-vetoed against what actually sounded (finding 0177). It is
  taken from the notes the span RENDERED, which are the surface the checker reads;
- the COMPANION STATE (`companion_state.CompanionState`, S10 S1.5a): each voice's close of the span
  before, from which the loop computes the span's companion SEED (`companion_seed`) and hands it to
  `realize_span`, which returns the state the span leaves. The loop states the decision in the trace:
  the flat `L2c companion` line and, through the per-span tally, the tree's realise leaf (D003).

Until S1.5a's thread is wired (its commit B), `thread_companions` gates the third: False -- every
production caller -- hands every span the EMPTY state, so every seed is NONE and every span start is
unseeded, HEAD's own per-span `prev` reset (inside the family); only S1.5a's dark reporter passes True.

**Solo presence.** A T seat is never rendered (prelude_voices.md S10 S1.4 B1): the texture planner seats a
`D.solo` span's non-runner T (`SpanTexture.tacet_voices`), keyed on the span's START bar (a span starting in a
`solo` owner turn, a block being its spans, so a span that merely OVERLAPS a solo bar sounds whole), and the
render renders such a span's runner alone (`realizer.realize_spun_delegate`), the runner carrying the FIGURE
whichever register leads (#0359). The loop ASSERTS that no rendered note lies in a tacet voice; it drops
nothing. (From S1.0 C7 to S1.4 the family rendered the pair and this loop dropped the marked voice.)

Nothing here draws (A005): the loop is a pure function of the plan it is handed. The model keeps
what is its own -- the trace tree built from the tallies returned here.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import FormalPlan, Note, Scoring
from realizer.companion_state import (
    EMPTY_COMPANION_STATE,
    NONE,
    CompanionSeed,
    CompanionState,
    companion_label,
    companion_seed,
)
from realizer.realize_plan import ResolvedPlan
from realizer.realize_seam import SpanCarry, empty_carry
from realizer.realize_span import realize_span
from realizer.spun_carry import EMPTY_SPUN_CARRY, SpunCarry, next_spun_carry
from tracer import Tracer


@dataclass(frozen=True)
class SpanTally:
    """One span's line in the trace tree's realise leaf: its per-voice note counts (index == voice), the companion
    seed the loop handed it, and that seed's trace text (`companion_label`; empty where nothing threads)."""
    voices: tuple[int, ...]
    seed: CompanionSeed
    companion_label: str


def voice_counts(*, notes: list[Note], voice_count: int) -> tuple[int, ...]:
    """Per-voice note counts for the trace's realise leaf (index == voice)."""
    counts = [0] * voice_count
    for n in notes:
        if 0 <= n.voice < voice_count:
            counts[n.voice] += 1
    return tuple(counts)


def render_spans(
    *, plan: FormalPlan, resolved: ResolvedPlan, scoring: Scoring, bar_length: Fraction,
    metre: tuple[int, int], tracer: Tracer, thread_companions: bool,
) -> tuple[list[Note], dict[int, SpanTally]]:
    """Render every figuration span of *plan* in bar order; return the notes and, per span start
    bar, its tally (`SpanTally`): the per-voice note counts of what it rendered -- nothing in the voices
    its planned texture seats T (`tacet_voices`, asserted: a solo renders its runner alone) -- and the
    companion seed it was handed.

    *thread_companions* is REQUIRED (L031) and exists only until S1.5a's thread is wired: True hands each
    span the companion state the span before it left, False the EMPTY state (module docstring).

    Every span must be VM-eligible: `vm_figure_bars` claims the pedal family and the spun
    families, and a span outside them has no `SpanRecipe` and is REFUSED here -- never a silent
    fall-through (S3.1). The close is a `CadenceSpec`, not a `FigurationSpec`, so it never
    reaches this loop."""
    notes: list[Note] = []
    counts: dict[int, SpanTally] = {}
    carry: SpanCarry = empty_carry()
    spun: SpunCarry = EMPTY_SPUN_CARRY
    companion: CompanionState = EMPTY_COMPANION_STATE
    for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
        assert fg.start_bar in resolved.span_recipes, (
            f"the span at bar {fg.start_bar} (figure_family {fg.figure_family!r}) has no VM "
            f"SpanRecipe: every figuration span must be VM-eligible. vm_figure_bars claims the "
            f"pedal family and the spun families; a span outside them cannot render (the close is "
            f"a CadenceSpec, not a FigurationSpec, so it never reaches here).")
        assert fg.texture is not None, (
            f"the span at bar {fg.start_bar} carries no planned texture: every span of a spun-path Form "
            f"is stamped by planner.texture_plan, and the render reads its tacet seats")
        seed: CompanionSeed = companion_seed(state=companion, spec=fg, scoring=scoring)
        label: str = companion_label(seed=seed, voice=fg.texture.principal)
        if seed.decision != NONE:
            tracer.trace_decision(f"L2c companion b{fg.start_bar} {label}")
        span_notes, carry, after = realize_span(
            spec=fg, resolved=resolved, scoring=scoring, bar_length=bar_length, metre=metre,
            harmonic_grid=plan.harmonic_grid, carry=carry, seed=seed, spun_carry=spun, tracer=tracer,
        )
        assert not {n.voice for n in span_notes} & fg.texture.tacet_voices, (
            f"the span at bar {fg.start_bar} rendered notes in voices "
            f"{sorted({n.voice for n in span_notes} & fg.texture.tacet_voices)} its texture seats T: a T seat is never "
            f"rendered -- a solo renders its runner alone (realizer.realize_spun_delegate), never render-and-drop "
            f"(prelude_voices.md S10 S1.4)")
        spun = next_spun_carry(notes=span_notes, spec=fg)
        companion = after if thread_companions else EMPTY_COMPANION_STATE
        notes.extend(span_notes)
        counts[fg.start_bar] = SpanTally(
            voices=voice_counts(notes=span_notes, voice_count=plan.voice_count), seed=seed, companion_label=label)
        tracer.trace_render_span(spec=fg, notes=span_notes, plan=plan)
    return notes, counts
