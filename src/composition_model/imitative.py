"""The imitative composition_model -- subject stated, answered, developed.

The engine's original (and still only fully-developed) grammar: fugue,
invention, ricercar (the three-voice **sinfonia** was excised 2026-06-28 with
the rest of the 3-voice machinery -- see docs/Tier3_Design/nvoice_readiness.md).
A subject pair is generated, stated through
the exordium exposition, then developed across entries and episodes over a
subject-fragment-sequenced harmonic grid. This strategy holds exactly the
behaviour that used to live behind `is_imitative` in brief_resolver,
formal_planner and driver.
"""

import logging
import random
from dataclasses import replace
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
    VALID_CODETTA,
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
from episode.episode_planner import plan_episodes
from exordium.exordium_recipe import load_recipe
from exordium.exordium_span import render_exordium
from entry.entry_renderer import render_entry
from planner import entry_planner
from planner.entry_planner_octaves import seam_octave_shift
from planner.invention_journey import draw_route, invention_dwell
from planner.harmonic_planner import plan_harmonic_grid
from planner.plan_invariants import validate_plan_invariants
from planner.progression_planner import assign_episode_progressions
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from tracer import NULL_TRACER, Tracer

_logger: logging.Logger = logging.getLogger(__name__)


def _last_pitch_per_voice_before(
    notes: list[Note], boundary: Fraction,
) -> dict[int, int]:
    """Each voice's most-recent realised pitch strictly before `boundary` -- the
    predecessor a re-entering line leaps from at the seam."""
    latest: dict[int, tuple[Fraction, int]] = {}
    for n in notes:
        if n.onset >= boundary:
            continue
        prev: tuple[Fraction, int] | None = latest.get(n.voice)
        if prev is None or n.onset >= prev[0]:
            latest[n.voice] = (n.onset, n.pitch)
    return {v: pitch for v, (_onset, pitch) in latest.items()}


def _reseat_entry_to_predecessor(
    *,
    spec: EntrySpec,
    prior_notes: list[Note],
    pair: GeneratedSubjectPair,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
) -> tuple[EntrySpec, list[Note]]:
    """Render a development entry; if any voice's opening note leaps beyond that
    voice's physical ceiling from its realised predecessor in `prior_notes`, whole-
    octave-shift that voice toward the predecessor (`seam_octave_shift`) and re-
    render from the corrected spec. The final cadence gets this in the driver
    (#0150); an interior entry did not, so a high-register or stretto entry could
    land 25-27 semitones above a low episode/CS tail -- an unplayable physical_leap
    (L003). The shift is whole-octave, so every vertical interval CLASS is preserved
    (no new parallel/dissonance), and the spec is corrected then re-rendered (D008:
    never a patched surface). Returns the (possibly shifted) spec and its notes."""
    rendered: list[Note] = render_entry(
        spec=spec, pair=pair, bar_length=bar_length,
        harmonic_grid=harmonic_grid, scoring=scoring,
    )
    if not rendered:
        return spec, rendered
    prev: dict[int, int] = _last_pitch_per_voice_before(
        notes=prior_notes, boundary=min(n.onset for n in rendered),
    )
    caps: dict = scoring.voice_capabilities()
    compass: dict[int, tuple[int, int]] = scoring.voice_compass()
    pitches_by_voice: dict[int, list[int]] = {}
    for n in sorted(rendered, key=lambda x: (x.onset, x.voice)):
        pitches_by_voice.setdefault(n.voice, []).append(n.pitch)
    shifts: dict[int, int] = {}
    for v in spec.octaves:
        cap = caps.get(v)
        ceiling: int | None = cap.max_leap if cap is not None else None
        if ceiling is None or v not in prev or v not in pitches_by_voice:
            continue
        k: int = seam_octave_shift(
            pitches=pitches_by_voice[v], prev_pitch=prev[v],
            max_leap=ceiling, compass=compass[v],
        )
        if k != 0:
            shifts[v] = k
    if not shifts:
        return spec, rendered
    new_spec: EntrySpec = replace(spec, octaves={
        v: [o + shifts.get(v, 0) for o in octs] for v, octs in spec.octaves.items()
    })
    return new_spec, render_entry(
        spec=new_spec, pair=pair, bar_length=bar_length,
        harmonic_grid=harmonic_grid, scoring=scoring,
    )


class ImitativeModel(CompositionModel):
    name = "imitative"

    # invention / ricercar INTERWEAVE: each voice states the subject and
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

        codetta = merged.get("codetta")
        if codetta not in VALID_CODETTA:
            raise ValueError(f"codetta must be in {VALID_CODETTA}, got {codetta!r}")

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
            codetta=codetta,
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
        # law throws if no route qualifies (planner.invention_journey; the retired
        # development_journey_{mode} lists mis-served the relative major / bVII).
        # `scope` no longer bounds length here -- the mined route length is fixed at
        # the corpus-typical (planner.invention_journey._ROUTE_LEN).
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
            # Phase S S1 (D003): name the head gesture that seeded the
            # subject's kopfmotiv (only set when gesture_pool_bias != 0).
            tracer.trace_decision(
                f"L1 Subject: kopfmotiv seeded by head gesture "
                f"{pair.gesture} (Phase S S1)"
            )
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
            pair=pair,
            tracer=tracer,
            # Confirm key-area arrivals with the elided applied-dominant pivot (the
            # interior-cadence confirmation design). Opt-in per genre (default off =
            # byte-identical); the invention/duetto set `confirm_key_seams: true`.
            pivot_seams=brief.confirm_key_seams,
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
        entries_by_bar: list[EntrySpec] = sorted(plan.entries, key=lambda e: e.bar)
        exposition: list[EntrySpec] = entries_by_bar[:plan.voice_count]
        development: list[EntrySpec] = entries_by_bar[plan.voice_count:]
        exposition_end: Fraction = (
            exposition[-1].bar - 1 + exposition[-1].entry_bars
        ) * bl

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
            # Reseat the entry's octave against the realised predecessor when its
            # seam would exceed the actuator's physical leap ceiling (#0150 sibling
            # for the interior entry): a high-register or stretto entry must not
            # land 25-27 semitones above a low CS/episode tail. `notes` so far is
            # the entry's body predecessor; the adaptive episodes render against the
            # reseated entry afterward, so this does not open a new exit seam.
            e, entry_notes = _reseat_entry_to_predecessor(
                spec=e, prior_notes=notes, pair=pair, bar_length=bl,
                harmonic_grid=plan.harmonic_grid,
                scoring=scoring,
            )
            notes.extend(entry_notes)
            tracer.trace_render_span(spec=e, notes=entry_notes, plan=plan)
            tracer.trace_decision(
                f"L2d Entry bar {e.bar}: treatment={e.treatment} "
                f"delay={e.delay} octaves={ {v: o[0] for v, o in e.octaves.items()} }"
            )
        return notes
