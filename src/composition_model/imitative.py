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
from common.domain_register import RegisterFrame
from fractions import Fraction
from pathlib import Path

from common.constants import (
    ROTATION_LEAD_STRATEGIES,
    SEED_FORM_JOURNEY_SALT,
    SEED_FORM_LEAD_SALT,
    TRIPLE_INVERSION_WARNING,
    VALID_ARCHETYPES,
    VALID_INVERSION_STEPS,
    VALID_STRETTO,
    WEAVE_LINE_COUNT,
)
from common.domain import (
    CadenceSpec,
    DevelopmentPlan,
    DeviceSchedule,
    DramaturgicArc,
    EntrySpec,
    EpisodeSpec,
    ExhibitionLedger,
    FormalPlan,
    GeneratedSubjectPair,
    HarmonicGrid,
    Note,
    ResolvedBrief,
    Scoring,
)
from composition_model.base import CompositionModel, ModelKnobs, PlanSpans
from composition_model.imitative_reservation import imitative_journey_bounds
from composition_model.imitative_sounding import entries_sounding, split_exposition
from entry.entry_alteration import unaltered
from composition_model.woven import is_woven
from common.entry_window import entry_window
from common.imitative_parts import lead_cycle
from episode.episode_planner import plan_episodes
from counterpoint.answer_transposition import answer_step_runs
from exordium.exordium_recipe import answer_voices, load_recipe
from exordium.exordium_span import render_exordium
from entry.entry_renderer import render_entry
from planner import entry_planner
from planner.development_placer import plan_development
from planner.entry_rotation_turns import entry_rotation_turns
from brief.brief_resolver_episode import resolve_development_keys
from planner.entry_pairs import pair_entries
from planner.key_arrivals import harmonic_journey
from planner.entry_variation import vary_statements
from planner.episode_variation import vary_episodes
from planner.handoff_mark_draw import draw_entry_rests
from planner.entry_planner_spans import _entry_bars, _recap_bar
from planner.exhibition_ledger import exhibition_line, ledger_for, mark_exchanges
from brief.brief_slice import slice_name
from brief.brief_voice_count import thematic_voices_of, voice_count_of
from imitative.imitative_journey_order import woven_transitions
from brief.brief_resolver_subject_length import is_long_subject
from imitative.imitative_journey import (
    LONG_SUBJECT_ROUTE_LENGTHS,
    ROUTE_LENGTHS,
    draw_route,
    invention_dwell,
)
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import arrival_count
from planner.key_planner_arrival_jitter import JourneyBounds, minimum_total_bars
from planner.journey_station_shape import journey_shape_for
from planner.pile_waves import pile_waves
from planner.plan_invariants import validate_plan_invariants
from planner.progression_planner import assign_episode_progressions
from planner.quality_source import quality_context
from planner.seam_grade_draw import draw_seam_grades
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

    def resolve_knobs(self, *, merged: dict, thematic_voices: int) -> ModelKnobs:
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
            or len(inversion_distances) != thematic_voices - 1
        ):
            raise ValueError(
                f"inversion_distances must be non-empty list of values in "
                f"{VALID_INVERSION_STEPS} with len == the thematic voices - 1 "
                f"({thematic_voices - 1}), got {inversion_distances!r}"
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
        # the corpus-typical (imitative.imitative_journey._ROUTE_LEN). The guard measures the
        # route under the placement `plan_spine` will give it: the genre's grammar slice's
        # station shares (ruling (b), `planner.journey_station_shape`). A LONG subject walks ONE
        # development key (operator 2026-10-05, "shorter journey instead";
        # long_subject_invention_form.md S7.3). So does a brief asking ONE development key (`development_keys: 1`, the
        # capriccio's short slow imitative section, toccata_implement.md S4e). A brief asking TWO (`development_keys: 2`)
        # walks the one-shorter route: the woven development's conditioned route (`driver_route`).
        keys: int = resolve_development_keys(merged)
        return draw_route(
            dwell=invention_dwell(),
            home_mode=mode_key,
            exposition_labels=exposition_labels,
            tonic=tonic,
            seed=seed,
            salt=SEED_FORM_JOURNEY_SALT,
            route_lengths=(LONG_SUBJECT_ROUTE_LENGTHS if is_long_subject(merged=merged)
                           else (keys,) if keys else ROUTE_LENGTHS),
            shape=journey_shape_for(slice_name=slice_name(merged=merged, key="device_grammar")),
            # The woven genres (a three-line frame) order their route by Bach's key-area transitions (S30): no
            # iii -> v, no V -> IV; every two-line genre keeps the dwell order.
            transitions=woven_transitions()[mode_key] if thematic_voices_of(
                merged=merged, voice_count=voice_count_of(merged=merged)) >= WEAVE_LINE_COUNT else None,
            # A one-key development asked by the brief leaves the exposition's dominant (S4e: else it often stays).
            exclude=frozenset({dominant_label}) if keys == 1 else frozenset(),
        )

    def emit_warnings(
        self, *, merged: dict, stretto: str, archetype: str,
    ) -> None:
        if list(merged["inversion_distances"]) == [9, 11] and stretto == "required":
            _logger.warning(TRIPLE_INVERSION_WARNING)

    def final_frame_authentic(self) -> bool:
        """True: an invention or duetto closes on a root-position V-I in its own two lines, as 18 of
        Bach's 19 two-voice inventions and duetti do (`cadence.finals_clausula`; operator ruling
        2026-09-29 scoped the gate to them). The sinfonia's three-line close keeps Bach's inner voices
        and is not asked (`cadence_line_walks`)."""
        return True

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

    def journey_bounds(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
    ) -> JourneyBounds:
        """The bars every key area must hold, imposed on the arrival DRAW (fingerprints W1 S4.7):
        each area exactly what the development draw's fit check will demand of it -- a statement
        and an episode (and the carried cadence's bar), the far point's area the pile the ledger
        owes there as well, the tonic return its statement, link, peroration and dominant
        preparation. Imposed HERE so nothing downstream has to move an arrival afterwards (D008);
        the arithmetic is `composition_model.imitative_reservation`'s."""
        return imitative_journey_bounds(brief=brief, pair=pair)

    def minimum_body_bars(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
    ) -> int:
        """The shortest body this brief's key journey can be allocated over.

        `journey_bounds` reserves the exposition, each key area (the far point's with its pile) and
        the tonic return; `key_planner_arrival_jitter` clamps the arrivals by those four bounds and
        `minimum_total_bars` is that clamp solved for the total. Both are handed the same dict by
        the same keywords, so the reservation and the floor cannot drift -- there is no second
        authority on the span arithmetic here."""
        return minimum_total_bars(
            arrivals=arrival_count(keys=brief.subject_key_path),
            **self.journey_bounds(brief=brief, pair=pair))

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
        register_frame: "RegisterFrame | None",
    ) -> PlanSpans:
        assert pair is not None, "the imitative model needs a subject pair"
        # The exposition states the formation's lead cycle once (plan_entries), while its LENGTH readers --
        # `dev_start` below, the journey reservation, the draw, the sounding split -- read `brief.thematic_voices`:
        # the reservation is inherited by both canon Forms, so it stays keyed on the brief (nvoice_parts.md S10.6
        # item 124). The two must agree. Both are the THEMATIC count, never the part count: where a formation leaves
        # parts out of `eligible` (trio_continuo.md S3; none ships since 2026-10-07) the Form plans only the parts that
        # carry the subject.
        assert scoring.formation is not None and len(lead_cycle(scoring.formation)) == brief.thematic_voices, (
            f"the imitative exposition states the formation's lead cycle once, and its length readers read the "
            f"brief's thematic_voices {brief.thematic_voices}, but the scoring's formation "
            f"({None if scoring.formation is None else scoring.formation.name}) cycles a different number of "
            f"parts; score the piece from a formation binding whose eligible parts number the brief's thematic voices")

        # The EXHIBITION LEDGER (fingerprints W2) is built here, before anything reads it: the
        # development's pile draws its size against the ledger's own floor, the entries mark each
        # combination as they place it, and the episodes read the exchanges out of it. The duetto
        # device schedule (duetto_genre.md S3) is what the ledger reads its deployable set from;
        # every other genre leaves those knobs at their byte-neutral defaults, so its ledger holds
        # only what the PAIR certifies. `ledger_for` is the ONE builder, shared with the journey
        # reservation that sized the far point's area for this same ledger's pile.
        schedule: DeviceSchedule = DeviceSchedule.from_brief(brief)
        ledger: ExhibitionLedger = ledger_for(brief=brief, pair=pair)
        entry_bars: int = _entry_bars(pair)
        assert entry_bars == brief.subject_length_bars, (
            f"the {brief.subject_length_bars}-bar subject frame drew a pair spanning "
            f"{entry_bars} bar(s): the journey reservation (journey_bounds) was computed from the "
            f"frame and the entry grid from the pair, so the two would disagree. Fix the library "
            f"row's durations or the frame it is filed under")
        recap_bar: int = _recap_bar(
            cadences=cadences, key_journey=key_journey, entry_bars=entry_bars,
            closing_episode_bars=brief.woven_idioms.closing_episode_bars)
        development: DevelopmentPlan = plan_development(
            brief=brief,
            entry_bars=entry_bars,
            key_journey=key_journey,
            dev_start=1 + brief.thematic_voices * entry_bars,
            recap_bar=recap_bar,
            ledger=ledger,
            # The pile in TIME (operator ruling 2026-09-28): the same fold the reservation sized
            # the far point's area by, so the draw demands exactly what the journey reserved.
            waves=pile_waves(ledger=ledger, pair=pair, entry_bars=entry_bars, woven=is_woven(brief=brief, pair=pair)),
            cadence_bars=frozenset(
                bar for c in cadences for bar in range(c.bar - c.bars + 1, c.bar + 1)),
            tracer=tracer,
        )
        entries: list[EntrySpec]
        entries, ledger = entry_planner.plan_entries(
            key_journey=key_journey,
            cadences=cadences,
            arc=arc,
            # The plan's seat search renders its candidates: from the UNALTERED row, so a development entry's
            # stored alterations never re-seat it (M3c.3 (b), `entry.entry_alteration.unaltered`).
            pair=unaltered(pair),
            voice_count=brief.thematic_voices,
            total_bars=total_bars,
            scoring=scoring,
            development=development,
            ledger=ledger,
            lead_strategy=brief.lead_strategy,
            # The woven lead schedule is seed-varied (A005: drawn in the
            # planner, replayed in the executor). round_robin ignores it.
            lead_rng=random.Random(brief.seed + SEED_FORM_LEAD_SALT),
            schedule=schedule,
            answer_voices=answer_voices(brief.exordium),
            answer_runs=answer_step_runs(pair),
            woven=is_woven(brief=brief, pair=pair),
            recap_bar=recap_bar,
        )
        # Where the genre names a restatement slice (the capriccio's fugue; "" keeps the plan byte-identical): middle
        # entries PAIRED in their key (toccata_implement.md S4c item 7, `planner.entry_pairs`), then each middle
        # statement VARIED at plan time (S4a V, S4c items 0 and 3).
        entries = vary_statements(entries=pair_entries(
            entries=entries, cadences=cadences, total_bars=total_bars, formation=scoring.formation,
            slice_name=brief.woven_idioms.restatement_variation, seed=brief.seed, tracer=tracer),
            pair=pair, slice_name=brief.woven_idioms.restatement_variation, seed=brief.seed, tracer=tracer)
        # The HARMONIC journey the episodes, their progressions and the grid read: the key journey, with the drawn
        # arrivals a bar early inside the episode before their entry (S4c item 4, `planner.key_arrivals`); the plan's
        # areas and its invariants keep `key_journey`. "" or a march (its frame cannot cross keys): the key journey.
        harmonic: list[tuple[int, str]] = harmonic_journey(
            key_journey=key_journey, entries=entries, cadences=cadences,
            slice_name=brief.woven_idioms.restatement_variation if brief.woven_idioms.episode_idiom else "",
            seed=brief.seed, tracer=tracer)
        # assign_episode_progressions gives every episode a moving-bass harmony (one root per
        # half-bar) so its tiling chord-tone figure stops re-stating a single held chord across
        # the bar (operator ruling 2026-08-21). Wrapped around plan_episodes -- above both the
        # planner and episode layers -- so it can call the mined grammar walker the episode layer
        # must not import (planner already imports episode).
        # The capriccio fugue's WALKED episodes then draw their material, varied laps and return (toccata_implement.md
        # S4c items 2, 5, 6; `planner.episode_variation`); "" or a march (no episode idiom) plans them as before.
        episodes: list[EpisodeSpec] = vary_episodes(episodes=assign_episode_progressions(
            # voice_count gates the diminished-degree withholding: a two-voice episode
            # cannot state a root-position diminished triad, so the walk never plans one.
            plan_episodes(
                entries=entries,
                cadences=cadences,
                key_journey=harmonic,
                pair=pair,
                voice_count=brief.thematic_voices,
                total_bars=total_bars,
                arc=arc,
                scoring=scoring,
                scope=brief.scope,
                development=development,
                recap_bar=recap_bar,
                ledger=ledger,
                schedule=schedule,
            ),
            seed=brief.seed,
            voice_count=brief.thematic_voices,
            # A same-key D.sequence panel draws its step from the genre's grammar slice (W6 3.1).
            slice_name=brief.device_grammar,
            metre=pair.metre,
            # A same-key link closes on its key's dominant, preparing the statement it hands to.
            key_journey=harmonic,
            # A woven genre's episodes each draw their sequence step (`planner.episode_sequence_draw`); "" none.
            episode_slice=brief.episode_sequences,
        ), pair=pair, slice_name=brief.woven_idioms.restatement_variation if brief.woven_idioms.episode_idiom else "",
            seed=brief.seed, tracer=tracer)
        # The exchanges are the last combinations placed, so the ledger is complete only here.
        ledger = mark_exchanges(ledger=ledger, episodes=episodes)
        tracer.trace_decision(
            exhibition_line(ledger=ledger, entries=entries, episodes=episodes))
        validate_plan_invariants(
            entries=entries,
            episodes=episodes,
            cadences=cadences,
            total_bars=total_bars,
            voice_count=brief.thematic_voices,
            key_journey=key_journey,
            development=development,
            ledger=ledger,
        )
        # The plan's owner turns, emitted from the entries and episodes; its post-condition is the voice
        # coverage (T1a, nvoice_parts.md S10.6 items 117-118), refused here, before the grid, as it always was.
        owners = entry_rotation_turns(entries=entries, episodes=episodes, total_bars=total_bars,
                                      voice_count=brief.thematic_voices,
                                      rotation=brief.lead_strategy in ROTATION_LEAD_STRATEGIES)
        # The trio's hand-off marks, drawn from its formation's Bach shares (T1d.2e, ruling (B)): only `entry` sounds.
        owners, rests = draw_entry_rests(schedule=owners, formation=scoring.formation, seed=brief.seed,
                                         metre=brief.metre, tracer=tracer)
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=harmonic,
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
                bar_length=metre_bar_length(metre=brief.metre), development_alterations=True,
            ),
            pair=pair if is_woven(brief=brief, pair=pair) else None,
            tracer=tracer,
            # Confirm key-area arrivals with the elided applied-dominant pivot (the
            # interior-cadence confirmation design). Opt-in per genre (default off =
            # byte-identical); the invention, duetto and sinfonia set `confirm_key_seams: true`.
            pivot_seams=brief.confirm_key_seams,
            # Each interior arrival's GRADE of approach (fingerprints W3), drawn from the genre's
            # `cadence_vocabulary` table whenever the seams are confirmed -- the seam pass refuses
            # an episode seam without one, and a genre that confirms none draws nothing. The woven
            # sinfonia stamps every seam light until W8 S5 (charter S5.1 item 18).
            seam_grades=draw_seam_grades(
                slice_name=brief.cadence_vocabulary, key_journey=harmonic, seed=brief.seed,
                woven=is_woven(brief=brief, pair=pair),
                tracer=tracer) if brief.confirm_key_seams else None,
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
            owner_schedule=owners,
            presence_rests=rests,
            rotation_owners=tuple(enumerate(owners.lead_by_bar(), start=owners.first_bar))
            if brief.lead_strategy in ROTATION_LEAD_STRATEGIES else (),
            march_follows_plan=bool(brief.episode_sequences), episode_idiom=brief.woven_idioms.episode_idiom,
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
            entries=plan.entries, voice_count=brief.thematic_voices, bar_length=bl,
        )

        # The exposition's entry spans start where the plan's span grid starts them (the entry's
        # window, common.entry_window, as driver_spans.plan_spans reads it), and the exordium ties no
        # note across one (R016).
        exordium_notes: list[Note] = render_exordium(
            pair=pair, brief=brief, exposition_end=exposition_end,
            harmonic_grid=plan.harmonic_grid, scoring=scoring,
            entry_starts=frozenset(entry_window(e, bl)[0] for e in exposition),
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
                f"cause={e.cause or '-'} combination={e.combination} "
                f"delay={e.delay} octaves={ {v: o[0] for v, o in e.octaves.items()} }"
            )
        return notes
