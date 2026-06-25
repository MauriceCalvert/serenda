"""The chordal composition_model — homophony (voices moving together over a bass).

The Texture-axis case-3 Form grammar (voice_instrument_model.md §2 / §6, finding
#0080). It is the figuration SPINE — subject-free, progression-driven, grid-built
— with one difference: where the figuration model spins a single figure over a
walking bass, the chordal model voices the grid as a HOMOPHONIC block (the upper
voices attack together on the beat, voice-led from chord to chord, over a continuo
bass). So it inherits the entire figuration plan (the key journey, the cadence
plan, the figuration spans that cover the body and build the grid) and overrides
only `render_body` — the realisation seam (genre_pluralism.md §11: a model is a
subclass + a registry entry + a genre YAML, no orchestrator edits).

The realisation (`chordal.chordal_renderer.render_chordal`) is the approach-A
frozen fold (OD-1): the continuo bass is frozen PRIOR context and the upper
voices are voice-led against it through the episode solver, so the chord
progression carries no parallel perfect / spacing breach (D004 / D010). The bass
is syncopated off the upper-chord attack, so the max-coincident-attacks rule (3b,
D013) holds at source.
"""

from fractions import Fraction

from common.domain import (
    FormalPlan,
    GeneratedSubjectPair,
    Note,
    ResolvedBrief,
    Scoring,
)
from chordal.chordal_renderer import render_chordal
from composition_model.figuration import FigurationModel


class ChordalModel(FigurationModel):
    """The figuration spine, realised as homophony. Inherits resolve / plan
    (the figuration key journey + spans + grid) and overrides only the render
    seam: the grid chords are voiced as a moving block over a continuo bass
    instead of a single figure over a walk."""

    name = "chordal"

    # --- Seam 3b: render -----------------------------------------------------

    def render_body(
        self,
        *,
        brief: ResolvedBrief,
        plan: FormalPlan,
        pair: GeneratedSubjectPair | None,
        scoring: Scoring,
        bar_length: Fraction,
        tracer: object,
    ) -> list[Note]:
        # Each figuration span covers a run of body bars in one local key; voice
        # its grid chords as a homophonic block over a continuo bass. The grid,
        # the cadence stamps and the register all come from the shared plan —
        # only the realisation differs from the figuration model.
        notes: list[Note] = []
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            span_notes: list[Note] = render_chordal(
                start_bar=fg.start_bar,
                bars=fg.bars,
                bar_length=bar_length,
                metre=brief.metre,
                harmonic_grid=plan.harmonic_grid,
                scoring=scoring,
                voice_count=plan.voice_count,
                frame_key=fg.from_key,
            )
            notes.extend(span_notes)
            tracer.trace_render_section(spec=fg, notes=span_notes, plan=plan)
        return notes
