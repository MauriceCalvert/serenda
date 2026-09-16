"""The imitative composition_model -- subject stated, answered, developed.

The engine's original (and still only fully-developed) grammar. It serves the
invention, duetto and sinfonia genres (corrected 2026-09-15: this said the
three-voice sinfonia was excised 2026-06-28 and listed fugue and ricercar;
data/genres/sinfonia.yaml was added on this Form at 290e4fef -- see
docs/Tier3_Design/nvoice_readiness.md).
A subject pair is generated, stated through
the exordium exposition, then developed across entries and episodes over a
subject-fragment-sequenced harmonic grid. This strategy holds exactly the
behaviour that used to live behind `is_imitative` in brief_resolver,
formal_planner and driver.
"""

import logging
import random
from fractions import Fraction
from pathlib import Path

from common.constants import (
    SEED_FORM_JOURNEY_SALT,
    SEED_FORM_LEAD_SALT,
    SEED_FORM_TIER2_SALT,
    SEED_FORM_VARIES_VOICE_ORDER,
    STRETTO_SEQUENCE_WARNING,
    TRIPLE_INVERSION_WARNING,
    VALID_ARCHETYPES,
    VALID_INVERSION_STEPS,
    VALID_STRETTO,
)
from common.domain import (
    CadenceSpec,
    DeviceSchedule,
    DramaturgicArc,
    EntrySpec,
    FormalPlan,
    GeneratedSubjectPair,
    HarmonicGrid,
    Note,
    ResolvedBrief,
    Scoring,
)
from composition_model.base import CompositionModel, ModelKnobs, PlanSpans
from composition_model.imitative_sounding import entries_sounding, split_exposition
from composition_model.woven import is_woven
from episode.episode_planner import plan_episodes
from counterpoint.answer_transposition import answer_step_runs
from exordium.exordium_recipe import answer_voices, load_recipe
from exordium.exordium_span import render_exordium
from entry.entry_renderer import render_entry
from planner import entry_planner
from imitative.imitative_journey import draw_route, invention_dwell
from planner.harmonic_planner import plan_harmonic_grid
from planner.plan_invariants import validate_plan_invariants
from planner.progression_planner import assign_episode_progressions
from planner.quality_source import quality_context
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from theory.metre import bar_length as metre_bar_length
from tracer import NULL_TRACER, Tracer

_logger: logging.Logger = logging.getLogger(__name__)


class ImitativeModel(CompositionModel):
    name = "imitative"

    # invention / duetto / sinfonia INTERWEAVE: each voice states the subject and
    # they trade and cross, which is impossible unless their compass overlap.
    # Empirically the parallel-perfect (D013) error rate tracks the overlap
    # (violin+cello 19 st and flute+cello 14 st compose clean; the recorder duo at
    # 11 st is borderline-but-viable; an oboe over a contrabass violone at 0 st fails
    # systematically). A perfect fifth of shared register is the floor a two-voice
    # interweave needs to trade and cross without being pinned into parallels.
    min_voice_overlap_semitones = 7

    # --- Seam 1: resolve -----------------------------------------------------

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        subject_length_bars = merged.get("subject_length_bars")
        if (
            not isinstance(subject_length_bars, int)
            or isinstance(subject_length_bars, bool)
            or subject_length_bars <= 0
        ):
            raise ValueError(
                f"subject_length_bars must be a single positive integer (bars), "
                f"got {subject_length_bars!r}"
            )

        inversion_distances = merged.get("inversion_distances")
        if (
            not isinstance(inversion_distances, list)
            or len(inversion_distances) == 0
            or not all(x in VALID_INVERSION_STEPS for x in inversion_distances)
            or len(inversion_distances) != voice_count - 1
        ):
            raise ValueError(
                f"inversion_distances must be non-empty list of values in "
                f"{VALID_INVERSION_STEPS} with len == voice_count - 1 "
                f"({voice_count - 1}), got {inversion_distances!r}"
            )

        stretto = merged.get("stretto")
        if stretto not in VALID_STRETTO:
            raise ValueError(f"stretto must be in {VALID_STRETTO}, got {stretto!r}")

        opening_degree = merged.get("opening_degree")
        if opening_degree not in {1, 5}:
            raise ValueError(f"opening_degree must be 1 or 5, got {opening_degree!r}")

        archetype_bias = merged.get("archetype_bias")
        if (
            not isinstance(archetype_bias, list)
            or len(archetype_bias) == 0
            or not all(x in VALID_ARCHETYPES for x in archetype_bias)
        ):
            raise ValueError(
                f"archetype_bias must be a non-empty list of values in "
                f"{VALID_ARCHETYPES}, got {archetype_bias!r}"
            )

        return ModelKnobs(
            subject_length_bars=subject_length_bars,
            inversion_distances=list(inversion_distances),
            stretto=stretto,
            opening_degree=opening_degree,
            archetype_bias=list(archetype_bias),
        )

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        # The exordium recipe is the exposition realiser; load it so a bad
        # name fails at resolve time, not deep in render.
        load_recipe(name=exordium_name, exordia_dir=exordia_dir)

    def journey_labels(
        self,
        *,
        merged: dict,
        mode_key: str,
        tonic: str,
        dominant_label: str,
        answer_interval: int,
        seed: int,
        scope: str,
    ) -> list[str]:
        # Mode-aware tonic labels (#0012): "I" (major) vs "i" (minor).
        if answer_interval == 5:
            exposition_labels: list[str] = [tonic, dominant_label]
        else:
            exposition_labels = [tonic, tonic]
        # The development ROUTE is a dwell-weighted draw from the corpus-mined
        # per-mode key-area alphabet (data/mined/inventions/invention_journey.yaml),
        # not a hardcoded genre list: the visited keys track Bach's rate while the
        # 0.44 opposite-mode guard keeps the home mode dominant and the no-fallback
        # law throws if no route qualifies (imitative.imitative_journey; the retired
        # development_journey_{mode} lists mis-served the relative major / bVII).
        # `scope` no longer bounds length here -- the mined route length is fixed at
        # the corpus-typical (imitative.imitative_journey._ROUTE_LEN).
        return draw_route(
            dwell=invention_dwell(),
            home_mode=mode_key,
            exposition_labels=exposition_labels,
            tonic=tonic,
            seed=seed,
            salt=SEED_FORM_JOURNEY_SALT,
        )

    def emit_warnings(
        self, *, merged: dict, stretto: str, archetype: str,
    ) -> None:
        if stretto == "required" and archetype == "sequence":
            _logger.warning(STRETTO_SEQUENCE_WARNING)
        if list(merged["inversion_distances"]) == [9, 11] and stretto == "required":
            _logger.warning(TRIPLE_INVERSION_WARNING)

    # --- Seam 3a: content ----------------------------------------------------

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
        subject_source: SubjectSource = DEFAULT_SUBJECT_SOURCE,
    ) -> GeneratedSubjectPair | None:
        pair: GeneratedSubjectPair = subject_source.generate(brief=brief)
        if pair.gesture is not None:
            # D003: name the gesture the subject was built from (head, spin, shape, close) --
            # recorded by a product-A construction (counterpoint.gesture_compose) or carried on
            # its committed library row (subject_dcp_render).
            tracer.trace_decision(f"L1 Subject: gesture {pair.gesture}")
        return pair

    # --- Seam 2: plan --------------------------------------------------------

    def align_journey(
        self,
        *,
        key_journey: list[tuple[int, str]],
        pair: GeneratedSubjectPair | None,
        voice_count: int,
        cadences: list[CadenceSpec],
    ) -> list[tuple[int, str]]:
        """Snap each key arrival onto a development-entry start so nothing straddles
        a key change (the engraver can then spell every note). KEY SEQUENCE (L017)
        untouched -- only the arrival bars move."""
        assert pair is not None, "the imitative model needs a subject pair"
        return entry_planner.align_journey_to_entries(
            key_journey=key_journey, pair=pair,
            voice_count=voice_count, cadences=cadences,
        )

    def build_spans(
        self,
        *,
        brief: ResolvedBrief,
        pair: GeneratedSubjectPair | None,
        scoring: Scoring,
        arc: DramaturgicArc,
        cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]],
        total_bars: int,
        content_rng: "RngSource",  # unused: the imitative body is subject-
                                       # derived, not a seed-varying surface
        tracer: Tracer = NULL_TRACER,
    ) -> PlanSpans:
        assert pair is not None, "the imitative model needs a subject pair"
        entry_voice_order: list[int] | None = None
        if SEED_FORM_VARIES_VOICE_ORDER:
            # Tier-2 seed knob (OD-1: wired but frozen at default False).
            entry_voice_order = random.Random(
                brief.seed + SEED_FORM_TIER2_SALT,
            ).choice([[0, 1], [1, 0]])

        # The duetto device schedule (bicinium_genre.md S3): threaded (via DeviceSchedule.from_brief)
        # to the entry and episode planners so the grail's certified devices deploy over the imitative
        # spans. Every other genre leaves the brief knobs at their byte-neutral defaults, so
        # `any_scheduled` is False and the planners behave exactly as today (additive proof S1.5).
        entries: list[EntrySpec] = entry_planner.plan_entries(
            key_journey=key_journey,
            cadences=cadences,
            arc=arc,
            pair=pair,
            voice_count=brief.voice_count,
            total_bars=total_bars,
            scoring=scoring,
            entry_voice_order=entry_voice_order,
            lead_strategy=brief.lead_strategy,
            # The woven lead schedule is seed-varied (A005: drawn in the
            # planner, replayed in the executor). round_robin ignores it.
            lead_rng=random.Random(brief.seed + SEED_FORM_LEAD_SALT),
            schedule=DeviceSchedule.from_brief(brief),
            answer_voices=answer_voices(brief.exordium),
            answer_runs=answer_step_runs(pair),
        )
        # assign_episode_progressions gives every episode a moving-bass harmony (one root per
        # half-bar) so its tiling chord-tone figure stops re-stating a single held chord across
        # the bar (operator ruling 2026-08-21). Wrapped around plan_episodes -- above both the
        # planner and episode layers -- so it can call the mined grammar walker the episode layer
        # must not import (planner already imports episode).
        episodes = assign_episode_progressions(
            # voice_count gates the diminished-degree withholding: a two-voice episode
            # cannot state a root-position diminished triad, so the walk never plans one.
            plan_episodes(
                entries=entries,
                cadences=cadences,
                key_journey=key_journey,
                pair=pair,
                voice_count=brief.voice_count,
                total_bars=total_bars,
                arc=arc,
                scoring=scoring,
                scope=brief.scope,
                schedule=DeviceSchedule.from_brief(brief),
            ),
            seed=brief.seed,
            voice_count=brief.voice_count,
        )
        validate_plan_invariants(
            entries=entries,
            episodes=episodes,
            cadences=cadences,
            total_bars=total_bars,
            voice_count=brief.voice_count,
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey,
            cadences=cadences,
            entries=entries,
            episodes=episodes,
            total_bars=total_bars,
            metre=brief.metre,
            # Every note the entries sound, accidentals included, so each entry window's chord holds
            # its chromatics (#0462) -- read through the renderers' own raw steps. The woven sinfonia
            # lays its surface after planning, so its grid is read from the subject pair instead.
            sounding=None if is_woven(brief=brief, pair=pair) else entries_sounding(
                entries=entries, pair=pair, brief=brief, scoring=scoring,
                bar_length=metre_bar_length(metre=brief.metre),
            ),
            pair=pair if is_woven(brief=brief, pair=pair) else None,
            tracer=tracer,
            # Confirm key-area arrivals with the elided applied-dominant pivot (the
            # interior-cadence confirmation design). Opt-in per genre (default off =
            # byte-identical); the invention/duetto set `confirm_key_seams: true`.
            pivot_seams=brief.confirm_key_seams,
            # The mined chord-quality draw, as the prelude takes it (#0384): opt-in per genre, off in every
            # shipped genre until its ear A/B is heard (operator ruling 2026-09-15, planner_authority.md
            # S11.7e), so every imitative grid without it is byte-identical.
            quality=quality_context(seed=brief.seed) if brief.draw_chord_quality else None,
        )
        return PlanSpans(
            entries=entries,
            episodes=episodes,
            figurations=[],
            harmonic_grid=harmonic_grid,
        )

    # --- Seam 3b: render -----------------------------------------------------

    def render_model_body(
        self,
        *,
        brief: ResolvedBrief,
        plan: FormalPlan,
        pair: GeneratedSubjectPair | None,
        scoring: Scoring,
        bar_length: Fraction,
        tracer: Tracer,
    ) -> list[Note]:
        assert pair is not None, "the imitative model needs a subject pair"
        bl: Fraction = bar_length
        notes: list[Note] = []
        exposition, development, exposition_end = split_exposition(
            entries=plan.entries, voice_count=plan.voice_count, bar_length=bl,
        )

        exordium_notes: list[Note] = render_exordium(
            pair=pair, brief=brief, exposition_end=exposition_end,
            harmonic_grid=plan.harmonic_grid, scoring=scoring,
        )
        notes.extend(exordium_notes)
        for e in exposition:
            span_notes: list[Note] = [
                n for n in exordium_notes
                if (e.bar - 1) * bl <= n.onset < (e.bar - 1 + e.entry_bars) * bl
            ]
            tracer.trace_render_span(spec=e, notes=span_notes, plan=plan)

        for e in development:
            entry_notes: list[Note] = render_entry(
                spec=e, pair=pair, bar_length=bl,
                harmonic_grid=plan.harmonic_grid, scoring=scoring,
            )
            notes.extend(entry_notes)
            tracer.trace_render_span(spec=e, notes=entry_notes, plan=plan)
            tracer.trace_decision(
                f"L2d Entry bar {e.bar}: treatment={e.treatment} "
                f"delay={e.delay} octaves={ {v: o[0] for v, o in e.octaves.items()} }"
            )
        return notes
