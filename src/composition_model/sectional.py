"""The SECTIONAL Form (docs/Tier3_Design/toccata.md S5 shape B, S6d): one plan owns a chain of contrasting
sections and hands each section's body to the span realizer that renders it.

At T1 the chain is the capriccio's free opening -- the SWEEP, a free line across the keyboard carried by both hands in
turn (`realizer.realize_sweep`), landing by a semitone into a running line over a STRUCK SUPPORT
(`realizer.realize_support`) -- and the engine's own close, which the base spine appends (`final_cadence_request`).
At T2 the Adagio goes on: its CHORDAL body across the related keys (`realizer.realize_chordal`, toccata.md S6h), and
where the drawn row's top runs into the close, a last struck support at the run's value. Its plan is
`composition_model.sectional_plan`. The Form is a technique, not a genre (M009): the genre file names the
witness slice its sections draw from (`plan_models:`), and nothing here names a genre.

The old `sectional` Form (deleted at T1, vm_migration.md S5.6a) was a seed-drawn running/chordal layout with no
corpus behind it; only the name carries over (toccata.md S5).
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from common.constants import FIGURE_FAMILY_CHORDAL, FIGURE_FAMILY_STRUCK_SUPPORT, FIGURE_FAMILY_SWEEP
from common.domain import (CadenceSpec, DramaturgicArc, FigurationSpec, FormalPlan, GeneratedSubjectPair, HarmonicGrid, Note, ResolvedBrief,
                           Scoring)
from common.domain_register import RegisterFrame
from common.range_guard import assert_in_range
from composition_model.base import CompositionModel, ModelKnobs, PlanSpans
from composition_model.sectional_arrangement import arrange_section, native_sectional_scoring, sectional_reference_scoring
from composition_model.sectional_close import seat_close
from composition_model.sectional_layout import piece_layout
from composition_model.sectional_plan import build_sections
from emission.emit import RawVoices, spell_and_emit
from realizer.realize_chordal import realize_chordal
from realizer.realize_support import realize_support
from realizer.realize_sweep import realize_sweep
from rng import RngSource
from theory.grid_harmony import slot_at
from tracer import NULL_TRACER, Tracer

_INERT_INVERSION: int = 7
# Which realizer renders a span of each section family (registry dispatch, A001).
_REALIZERS = {FIGURE_FAMILY_SWEEP: realize_sweep, FIGURE_FAMILY_STRUCK_SUPPORT: realize_support,
              FIGURE_FAMILY_CHORDAL: realize_chordal}


def _section_notes(
    *, spec: FigurationSpec, grid: HarmonicGrid, scoring: Scoring, metre: tuple[int, int], tracer: Tracer,
) -> list[Note]:
    """Realise one section in its own scoring before any arrangement."""
    assert spec.figure_family in _REALIZERS, (
        f"the span at bar {spec.start_bar} runs {spec.figure_family!r}; the sectional Form renders "
        f"{sorted(_REALIZERS)}")
    raw: RawVoices = _REALIZERS[spec.figure_family](
        spec=spec, grid=grid, scoring=scoring, metre=metre, tracer=tracer)
    return [replace(n, local_key=slot_at(grid=grid, onset=n.onset).local_key)
            for n in spell_and_emit(raw=raw, harmonic_grid=grid)]


class SectionalModel(CompositionModel):
    name = "sectional"

    def resolve_knobs(self, *, merged: dict, thematic_voices: int) -> ModelKnobs:
        # A free opening states no subject, so every knob here is inert and exists only to keep the shared
        # ResolvedBrief typed -- the defaults the other non-imitative Forms supply.
        # lawcheck: L029 inert subject geometry -- a Form with no subject reads no knob here
        return ModelKnobs(
            subject_length_bars=1,  # lawcheck: L029 inert -- this Form states no subject
            inversion_distances=[_INERT_INVERSION] * max(1, thematic_voices - 1),
            stretto="none", opening_degree=1,  # lawcheck: L029 inert -- no exposition to place
            archetype_bias=["scalar"],  # lawcheck: L029 inert -- no figure is biased here
        )

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        """One key: every capriccio section is in the tonic (toccata.md S2.2 rule 5)."""
        return [tonic]

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    def generate_pair(self, *, brief: ResolvedBrief, tracer: Tracer) -> GeneratedSubjectPair | None:
        """No subject: the opening runs a free line, it states no theme."""
        return None

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        """The sections' own lengths summed (`sectional_layout.piece_layout`): the drawn free line's bars, the drawn
        Adagio opening's and the drawn body's. A requested length cannot be honoured -- each section's length is its
        witness's -- so `--bars` is refused."""
        assert brief.schedule_bars is None, (
            f"{brief.genre}: the sectional Form's length is its drawn sections' own; drop --bars")
        return piece_layout(brief=brief).body_bars

    def plan_spine(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, body_bars: int, jitter_rng: RngSource | None,
        arc: DramaturgicArc, scoring: Scoring, metre: tuple[int, int], templates_path: Path, inversion_interval: int,
        cadence_rng: RngSource, tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        """The base spine's cadences (a continuous piece's one final, in the home key) and the key journey the drawn
        body tours (toccata.md S6h.3): the Adagio's key areas, read from the layout `build_spans` reads (A005), as the
        device schedule's spine owns its journey. `journey_labels` stays the tonic alone."""
        _home_only, cadences = super().plan_spine(
            brief=brief, pair=pair, body_bars=body_bars, jitter_rng=jitter_rng, arc=arc, scoring=scoring, metre=metre,
            templates_path=templates_path, inversion_interval=inversion_interval, cadence_rng=cadence_rng,
            tracer=tracer)
        return piece_layout(brief=brief).journey, cadences

    def body_floor(self, *, brief: ResolvedBrief) -> int:
        """The sections' own length: the body IS its drawn sections, each a whole Bach witness row, so the shared
        floor guards nothing here (913's free line at the 32nd is three bars, toccata.md S6e.2)."""
        return self.body_bars(brief=brief)

    def final_frame_authentic(self) -> bool:
        """False: the authentic-frame gate is scoped to the invention and the duetto (2026-09-29 ruling)."""
        return False

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring, arc: DramaturgicArc,
        cadences: list[CadenceSpec], key_journey: list[tuple[int, str]], total_bars: int, content_rng: RngSource,
        tracer: Tracer = NULL_TRACER, register_frame: "RegisterFrame | None",
    ) -> PlanSpans:
        arranged = brief.genre == "capriccio" and not native_sectional_scoring(scoring)
        reference = sectional_reference_scoring() if arranged else scoring
        figurations, grid = build_sections(brief=brief, scoring=reference, cadences=cadences, key_journey=key_journey,
                                           total_bars=total_bars, content_rng=content_rng, tracer=tracer)
        if arranged:
            figurations = [replace(spec, arranged_notes=arrange_section(
                notes=_section_notes(spec=spec, grid=grid, scoring=reference, metre=brief.metre, tracer=tracer),
                scoring=scoring, reference=reference,
            )) for spec in figurations]
            return PlanSpans(entries=[], episodes=[], figurations=figurations, harmonic_grid=grid)
        seated: list[CadenceSpec] = seat_close(
            cadences=cadences, figurations=figurations, scoring=scoring,
            request=self.final_cadence_request(brief=brief, scoring=scoring), tracer=tracer)
        return PlanSpans(entries=[], episodes=[], figurations=figurations, harmonic_grid=grid, cadences=seated)

    def render_model_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan, pair: GeneratedSubjectPair | None, scoring: Scoring,
        bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        """Each section span through its realizer, spelled once per span, every note keyed to its own slot (#0179)."""
        notes: list[Note] = []
        for spec in sorted(plan.figurations, key=lambda f: f.start_bar):
            spelled = list(spec.arranged_notes) if spec.arranged_notes is not None else _section_notes(
                spec=spec, grid=plan.harmonic_grid, scoring=scoring, metre=brief.metre, tracer=tracer)
            assert_in_range(notes=spelled, scoring=scoring,
                            where=f"sectional span bars {spec.start_bar}-{spec.start_bar + spec.bars - 1}")
            notes.extend(spelled)
        return notes
