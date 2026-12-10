"""The composition_model strategy interface (the Form-axis grammar).

Law A001 + composition_model/_readme.md (genre_pluralism.md S11, retired at
6d27e2b8): a composition_model is *data-driven code* -- a
strategy, selected by registry dispatch on the `composition_model` name,
never an `if composition_model == ...` chain through resolver / planner /
driver. Each concrete model encapsulates the model-divergent behaviour at
the three coupling seams the (retired) S11 code review identified:

  1. resolve  -- which knobs it reads (resolve_knobs), whether it loads an
                exordium recipe (prepare_exordium), how it builds the key
                journey (journey_labels), whether it pins the metre
                (pinned_metre), what brief-time warnings it emits
                (emit_warnings).
  2. plan     -- its span grammar and invariant subset (build_spans).
  3. render   -- whether it needs a subject pair (generate_pair) and how it
                renders its body spans (render_body).

Everything else (cadence planning, the harmonic spine, humanisation, the
checker, the final sort + writers) is genre-agnostic and stays in the
shared orchestrators. Adding a model is a new subclass + a registry entry
+ a genre YAML -- no edits to the orchestrators.
"""

from common.domain_register import RegisterFrame
from abc import ABC, abstractmethod
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from common.close_order import close_body_reach, close_compasses, close_one_body
from common.constants import MIN_BODY_BARS
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    EntrySpec,
    EpisodeSpec,
    FigurationSpec,
    FormalPlan,
    GeneratedSubjectPair,
    HarmonicGrid,
    LineNote,
    Note,
    ResolvedBrief,
    Scoring,
)
from common.domain_break_plan import BreakPlan
from common.domain_breath_plan import BreathPlan
from common.domain_owner_schedule import OwnerSchedule
from common.domain_metric_grouping import MetricGrouping
from common.domain_presence import PresenceRest
from common.domain_ground import PlannedGround
from planner.cadence_final_draw import FinalCadenceRequest
from planner.cadence_planner import plan_cadences
from planner.journey_station_shape import journey_shape_for
from planner.key_planner import allocate_key_bars
from planner.key_planner_arrival_jitter import JourneyBounds
from rng import RngSource
from tracer import NULL_TRACER, Tracer

# The perpetual-motion rhythmic archetype (brief_resolver_affect.VALID_RHYTHMIC_ARCH):
# the one whose final must keep running, so it draws a retrieved gesture.
_RHYTHMIC_RUNNING: str = "running"


@dataclass(frozen=True)
class ModelKnobs:
    """The subject/answer-geometry knob bundle a model contributes to the
    ResolvedBrief. The imitative model validates these from the genre YAML;
    the non-imitative models supply inert, schema-valid defaults (no knob is
    read on their path) so the shared ResolvedBrief stays fully typed."""

    subject_length_bars: int
    inversion_distances: list[int]
    stretto: str
    opening_degree: int
    archetype_bias: list[str]


@dataclass(frozen=True)
class PlanSpans:
    """A model's planned spans + the harmonic grid built over them. The
    imitative model fills entries/episodes and leaves figurations empty; the
    models that plan figuration spans -- periodic, device_schedule, prelude_arch,
    and the two canon Forms, whose FigurationSpecs are ground cycles -- do the
    reverse. The genre_pluralism R1 (retired at 6d27e2b8) typed-spans
    generalisation lives, for now, in these three parallel lists."""

    entries: list[EntrySpec]
    episodes: list[EpisodeSpec]
    figurations: list[FigurationSpec]
    harmonic_grid: HarmonicGrid
    # The SOLVED canon (canon_engine.md spec section 17, canon_breathing_solution.md Stage B): the
    # canon engine rehearses its pair once, at plan time, because the harmonic grid is INFERRED from
    # the solved notes and so cannot exist before them. The render then reads the solution off the
    # plan instead of re-solving -- one solve per piece, and no way for a render-time re-solve to
    # disagree with the grid the plan was built on. None for every other model.
    canon: "object | None" = None
    # The voice pairs whose crossing this model PLANS over the body (L004's "intentional and
    # marked" clause, #0356). A model declares it; only the canon engine does, and only when its
    # preset says `crossing_exempt: true` -- the images are each other's invertible image, so their
    # register inversion is the design, not a fault. Empty everywhere else, so the driver's span
    # grid is byte-identical for every other genre.
    crossing_exempt_pairs: tuple[tuple[int, int], ...] = ()
    # The planned line (cello_prelude.md S8.14), handed to `FormalPlan.line`. Empty for every Form
    # that lays its surface at render time instead of planning it.
    line: tuple[LineNote, ...] = ()
    # The planned line's GRIP tones (chaconne/_readme.md S8.3): a double stop's second note, struck and released with
    # the line note at its onset. Handed to `FormalPlan.line_grips`; empty for every line that stops no string.
    line_grips: tuple[LineNote, ...] = ()
    # WHO carries the running figure in every body bar, and why (prelude_voices.md S4.4), handed to
    # `FormalPlan.owner_schedule`: planned by the spun-path Forms (device_schedule's period_pair,
    # prelude_arch's even_split). None for every Form that plans no owner schedule.
    owner_schedule: OwnerSchedule | None = None
    # The PRESENCE RESTS the plan draws (T1d.2e: the trio's `entry` marks, `planner.handoff_mark_draw`), handed to
    # `FormalPlan.presence_rests`. Empty for every Form that draws no hand-off mark.
    presence_rests: tuple[PresenceRest, ...] = ()
    metric_groupings: tuple[MetricGrouping, ...] = ()
    # The OWNER of every body bar as (bar, part), emitted ONLY by a rotation-law plan (T1d.2f: the weave's march owner
    # carries the running cell and never supports), handed to `FormalPlan.rotation_owners`. Empty everywhere else.
    rotation_owners: tuple[tuple[int, int], ...] = ()
    ground: PlannedGround | None = None
    # Whether the weave's episode marches FOLLOW the plan's episode roots (a woven genre naming `episode_sequences`,
    # 2026-10-03; `weave.weave_march_plan`), handed to `FormalPlan.march_follows_plan`. False everywhere else.
    march_follows_plan: bool = False
    # The Bach population whose episode idiom the FRAGEN episodes follow (`ResolvedBrief.woven_idioms.episode_idiom`), handed to
    # `FormalPlan.episode_idiom`. "" everywhere else.
    episode_idiom: str = ""
    # The PHRASE BREATHS (stage BR): every phrase end the walk considered and the breaths it took, handed to
    # `FormalPlan.breath_plan`, planned by the spun-path Forms before fill 1. None for every other Form.
    breath_plan: BreathPlan | None = None
    # The BREAK PLAN (prelude_break_plan.md S5.1, its swell's co-run outcome since A3b), handed to
    # `FormalPlan.break_plan` so the trace reads the plan that composed. None for every Form that draws none.
    break_plan: BreakPlan | None = None
    # The cadences RE-STATED by a Form that seats its own close from its plan (the sectional Form stamps the final's
    # register handover -- `gather_target`, `body_floor` -- from the sections it planned, toccata.md S6d.2 item 8,
    # where a `register_slice` genre takes it from its register frame). Same cadences, same bars, asserted by the
    # planner. None for every other Form: the spine's cadences stand.
    cadences: list[CadenceSpec] | None = None


class CompositionModel(ABC):
    """One Form-axis grammar. Subclasses are stateless singletons held in the
    registry (composition_model/__init__.py)."""

    #: the `composition_model` value this strategy answers to.
    name: str

    #: Minimum semitone overlap the grammar needs between ADJACENT voices'
    #: instrument compass (consecutive parts of the formation's vertical order,
    #: across bodies: `common.imitative_parts.vertical_order`, the parts core's
    #: K10). 0 (the default) means no requirement: a melody +
    #: accompaniment or keyboard grammar does not interweave, so its voices may
    #: sit in wholly separate registers. A POSITIVE value means the voices must
    #: SHARE register to fulfil the grammar (interweaving counterpoint) -- checked
    #: before generation (`driver_resolve._assert_compass_overlap`) so a consort
    #: that cannot possibly interweave fails fast with a clear message instead of
    #: the generator being forced into parallel perfects (D013).
    min_voice_overlap_semitones: int = 0

    #: The TENURE LAWS this Form runs (common.constants_texture.TENURE_LAWS; prelude_voices.md S4.4,
    #: nvoice_parts.md S4.2), empty for a Form that plans no owner schedule. A Form that runs any composes only
    #: with a TEXTURE PRESET naming one of them (the genre's `texture:`, S4.3), which chooses the law -- keyed on
    #: the Form, never on a genre name (M010): `brief_resolver_texture` requires the key and a member law where
    #: this is set and refuses the key everywhere else, and the Form asserts the law again where it plans.
    tenure_laws: frozenset[str] = frozenset()
    #: The DEVICE TABLE this Form reads (common.constants_texture.DEVICE_TABLE_REFERENCES), set with
    #: `tenure_laws`: its texture preset must name it (`brief_resolver_texture`), so a preset cannot say
    #: one table while the Form reads another (S1.0 C21).
    device_table: str = ""

    @property
    def requires_texture(self) -> bool:
        """Whether this Form composes only with a texture preset: exactly when it runs a tenure law."""
        return bool(self.tenure_laws)

    # --- Seam 1: resolve -----------------------------------------------------

    @abstractmethod
    def resolve_knobs(self, *, merged: dict, thematic_voices: int) -> ModelKnobs:
        """Validate (imitative) or default (non-imitative) the subject knobs."""

    @abstractmethod
    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        """Load the exordium recipe iff this model has an exposition."""

    @abstractmethod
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
        """The Roman-numeral key-journey labels this model travels (when the
        brief does not pin an explicit key_journey)."""

    @abstractmethod
    def emit_warnings(
        self, *, merged: dict, stretto: str, archetype: str,
    ) -> None:
        """Brief-time advisory warnings (e.g. L021 stretto/inversion geometry).
        No-op for models without subject geometry."""

    required_home_mode: str | None = None
    variable_bar_metre: bool = False

    def check_brief_compatibility(self, *, brief: ResolvedBrief) -> None:
        """Check the form-owned requirements that can be decided before planning."""

    def pinned_metre(self, *, merged: dict, seed: int, mode: str) -> tuple[int, int] | None:
        """The metre this Form composes in whatever the genre declares, or None to let the resolver
        draw it from the genre's palette (`brief_resolver_metre`). Asked once at resolve time, before
        tempo reads the metre. A Form that follows a model piece (the solo line, cello_prelude.md
        S8.10) composes in that piece's metre; every other Form returns None, so its draw is
        untouched."""
        return None

    # --- Seam 3a: content ----------------------------------------------------

    @abstractmethod
    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
    ) -> GeneratedSubjectPair | None:
        """Generate the subject pair (imitative) or None (no subject)."""

    # --- Seam 2 (pre): length is an OUTPUT (S4.2) ----------------------------

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        """The bars this model's own harmonic journey takes, by summing its spans.

        ABSTRACT by intent -- a default would silently re-introduce a magic
        length. The derivation must not depend on the total, or it is circular:
        `build_spans` takes `total_bars` as an input and always will (S4.1).

        A model that has not yet authored its derivation does NOT override this;
        it appears in `formal_planner._LENGTH_DEBT_MODELS` instead and keeps the
        seed draw until the derivation is written. There is no third state."""
        raise NotImplementedError(
            f"{type(self).__name__} does not derive its own length. Either author "
            f"body_bars from this model's own grammar -- never from the total, "
            f"which would be circular -- or list it in "
            f"formal_planner._LENGTH_DEBT_MODELS to keep the seed draw until it is "
            f"written"
        )

    # --- Seam 2 (pre): the final cadence, known before the body (#0346) ------

    def final_running_subdivision(
        self, *, rhythmic_archetype: str, continuous_flow: bool, base_subdivision: int,
    ) -> Fraction | None:
        """The surface motion the FINAL must keep, or None for a family-drawn template close (or no
        close at all).

        A running piece draws its final from Bach's real finals so the close keeps the surface
        motion (operator ruling 2026-08-21). A CONTINUOUS-FLOW piece qualifies whatever its rhythmic
        archetype: it runs unbroken to a single authentic close (no interior cadences), so its final
        must be a real Bach cadence too, never a stamped bare octave -- the motion prelude is
        `dotted` yet spins a 16th surface, and a template there is a silent fallback the operator
        ruled out (2026-08-24, "we use Bach's actual cadences"; retrieval itself has no fallback,
        L030). A model whose final policy differs overrides this.

        It takes the three brief values it reads, not the brief, because it is asked TWICE: by
        `final_cadence_request` from the resolved brief, and by the brief resolver BEFORE the brief
        exists, to offer only metres whose final can be drawn (`brief_resolver_metre`,
        `cadence.final_coverage`). One policy, so the metre draw and the close cannot disagree."""
        running: bool = rhythmic_archetype == _RHYTHMIC_RUNNING or continuous_flow
        return Fraction(1, base_subdivision) if running else None

    @abstractmethod
    def final_frame_authentic(self) -> bool:
        """Whether this Form's TWO-voice retrieved final must be a root-position V-I in its own two
        lines (`cadence.finals_clausula`): the landing frame drops Bach's inner voices, and where the
        cadence lived there the stamped pair is no cadence at all (BWV 604 in duetto D/37).

        Stated by every Form, never defaulted (L031): "nobody said" must not read as "off". Asked
        TWICE like `final_running_subdivision` -- by `final_cadence_request` and by the brief resolver
        before the brief exists (`brief_resolver_metre`) -- so the metre draw and the close agree."""

    def final_cadence_request(
        self, *, brief: ResolvedBrief, scoring: Scoring,
    ) -> FinalCadenceRequest | None:
        """The FINAL cadence's inputs -- the ONE statement of them (#0346). This model's spine
        BUILDS its final from it, and the length routes (`--bars` in the driver, the mined total in
        `formal_planner`) narrow a PIECE length to the body by the span it draws, so the close the
        piece appends is the close its length was narrowed by (`planner.cadence_final_draw`). None
        is a Form that appends no close at all.

        The voice count the draw reads is the scoring's, and the brief resolver filtered the metre
        by the brief's: the assert holds them to one number, so a metre the resolver judged drawable
        is judged at the voice count the close is actually drawn at."""
        assert len(scoring.assignments) == brief.voice_count, (
            f"the scoring seats {len(scoring.assignments)} voices but the brief resolved "
            f"{brief.voice_count}: the metre was filtered for a close at the brief's voice count, so "
            f"the two must agree -- fix the consort binding")
        return FinalCadenceRequest(
            local_key=brief.home_key, metre=brief.metre, voice_count=len(scoring.assignments),
            final_family=brief.final_family,
            running_subdivision=self.final_running_subdivision(
                rhythmic_archetype=brief.rhythmic_archetype, continuous_flow=brief.continuous_flow,
                base_subdivision=brief.base_subdivision),
            seed=brief.seed,
            authentic_frame=self.final_frame_authentic(),
            # In CLOSE ORDER (common.close_order, S02: the order the render maps the gesture's lines onto the
            # parts), and the compass the CHECKER gates on -- a retrieved final that cannot be seated inside it is
            # rejected at the draw rather than rendered out of range (#0481).
            compasses=close_compasses(scoring=scoring),
            one_body=close_body_reach(scoring=scoring),
            close_one_body=close_one_body(scoring=scoring),
        )

    # --- Seam 2a: spine ------------------------------------------------------

    def journey_bounds(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
    ) -> JourneyBounds:
        """Extra bounds this model puts on the key journey's arrival draw, as
        `allocate_key_bars` keywords. Empty by default, so a model that says nothing keeps the
        generic `MIN_KEY_AREA_BARS` spacing. The imitative model reserves the bars its
        development and its tonic return must hold (fingerprints W1 S4.7): a key arrival is
        ESTABLISHED by a subject statement preceded by an episode, so the spacing is the
        subject's own length plus the shortest renderable episode, and the far point's area also
        holds the pile the PAIR's exhibition ledger owes there -- which is why the pair is passed
        (the O3 fix) -- imposed at the DRAW, never by moving an arrival afterwards (D008)."""
        _ = (brief, pair)
        return JourneyBounds()

    def minimum_body_bars(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
    ) -> int:
        """The shortest body that can carry this model's own spans for THIS brief and pair -- a
        floor on the length draw (`planner.formal_planner._resolve_body_length`), not a length.

        Zero by default, so every model that states no span arithmetic is untouched and the
        drawn length stands exactly as before. A model that DOES reserve bars (the imitative
        one, whose `journey_bounds` reserves the exposition, each key area -- the far point's
        with the pile its ledger owes -- and the tonic return) states the same arithmetic here,
        so a length can never be drawn that its own journey cannot then be allocated over."""
        _ = (brief, pair)
        return 0

    def body_floor(self, *, brief: ResolvedBrief) -> int:
        """The shortest body this Form may derive at all (`planner.formal_planner`'s assert): the shared floor
        `MIN_BODY_BARS`, which guards a Form whose length is DRAWN against a degenerate draw. A Form whose body is
        exactly its drawn sections states its own (the sectional Form)."""
        _ = brief
        return MIN_BODY_BARS

    def plan_spine(
        self,
        *,
        brief: ResolvedBrief,
        pair: GeneratedSubjectPair | None,
        body_bars: int,
        jitter_rng: "RngSource | None",
        arc: DramaturgicArc,
        scoring: Scoring,
        metre: tuple[int, int],
        templates_path: Path,
        inversion_interval: int,
        cadence_rng: "RngSource",
        tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        """The model-agnostic spine: the key-bar journey + the cadence plan.

        ``body_bars`` is the BODY's length: the journey is allocated over it and the final cadence
        is planned at its last bar and APPENDED past it by the close engine (close_append,
        unified_close.md Stage 3), so the returned cadences reach ``body_bars + final.bars`` and
        the piece is that long. A spine that tiles or scales anything to the piece must read the
        piece total off the appended cadences (`close_append.piece_total_bars`), exactly as
        `build_spans` will receive it -- the two tilings must stay in lock-step (A005).

        ``pair`` is the subject pair `build_spans` will receive (None for a model that draws
        none). The default spine hands it to `journey_bounds`: the imitative reservation sizes the
        far point's key area by the pile the pair's exhibition ledger owes there (the O3 fix).

        The default is the shared behaviour of every model that does not
        override it (imitative, canon_engine, prelude_arch) -- `allocate_key_bars`
        (last arrival anchored late) + the arc-driven `plan_cadences`. The journey is
        placed by the brief's `device_grammar` slice's measured station shares when the
        genre names one, else by the spec's historical shape (`journey_shape_for`). A model
        whose *time-governor* differs (the periodic model's binary I->V || V->I
        motion, with a structural medial cadence at the midpoint; the canon and
        device_schedule spines) overrides this; the
        genre_pluralism R1 "model-defined spans" seam at the spine (design doc
        retired at 6d27e2b8)."""
        key_journey: list[tuple[int, str]] = allocate_key_bars(
            keys=brief.subject_key_path,
            total_bars=body_bars,
            jitter_rng=jitter_rng,
            shape=journey_shape_for(slice_name=brief.device_grammar),
            **self.journey_bounds(brief=brief, pair=pair),
        )
        # The FINAL is built from this model's one statement of it (`final_cadence_request`: a
        # retrieved Bach final for a running or continuous piece, else the family-drawn template),
        # the same request the length routes narrowed the piece by (#0346).
        cadences: list[CadenceSpec] = plan_cadences(
            key_journey=key_journey,
            arc=arc,
            body_bars=body_bars,
            metre=metre,
            scoring=scoring,
            templates_path=templates_path,
            inversion_interval=inversion_interval,
            cadence_rng=cadence_rng,
            final=self.final_cadence_request(brief=brief, scoring=scoring),
            continuous=brief.continuous_flow,
            carried=brief.carry_interior_cadence,
            tracer=tracer,
        )
        return key_journey, cadences

    def align_journey(
        self,
        *,
        key_journey: list[tuple[int, str]],
        pair: GeneratedSubjectPair | None,
        voice_count: int,
        cadences: list[CadenceSpec],
    ) -> list[tuple[int, str]]:
        """Re-place the key ARRIVALS now that the pair and cadence spine are known.

        The default is a no-op (the planned journey stands), and no model re-places them
        today: the two canon models override it only to return the journey unchanged. The
        imitative model's key-arrival SNAP (`entry_planner_alignment`) was deleted with
        fingerprints W1: its arrivals are clamped at the DRAW instead
        (`ImitativeModel.journey_bounds`), so nothing downstream moves one (D008). Applied by
        `formal_planner` before the spans AND the trace, so a model that did re-place its
        arrivals would make the aligned journey the single source of truth."""
        return key_journey

    # --- Seam 2b: spans ---------------------------------------------------

    @abstractmethod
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
        content_rng: "RngSource",
        tracer: Tracer = NULL_TRACER,
        register_frame: "RegisterFrame | None",
    ) -> PlanSpans:
        """Build the model's spans, validate its invariant subset, and
        build the harmonic grid over them.

        `content_rng` is the planner's surface-content variety stream (A005:
        RNG in the planner). A model uses it to draw seed-varying body choices
        -- the periodic model draws its gait melody variant from it; models
        with no such variety ignore it."""

    # --- Seam 3b: render -----------------------------------------------------

    def render_body(
        self,
        *,
        brief: ResolvedBrief,
        plan: FormalPlan,
        pair: GeneratedSubjectPair | None,
        scoring: Scoring,
        bar_length: Fraction,
        tracer: Tracer,
    ) -> list[Note]:
        """The body-render seam: a straight delegate to the model's own body.

        This was once THE ONE DISPATCH POINT for a `data/genres/` -> `data/grammars/`
        deep-grammar bridge (E2), but that bridge only ever served the ritornello Form,
        which was cut entire (the retired rename_hygiene plan, Phase 3, 2026-09-02). No genre names a
        grammar, so the seam now delegates unconditionally; it is kept as the public
        body-render entry point the driver calls.
        """
        return self.render_model_body(
            brief=brief, plan=plan, pair=pair, scoring=scoring,
            bar_length=bar_length, tracer=tracer)

    @abstractmethod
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
        """Render the model's OWN body spans (everything but the shared cadences and
        the shared adaptive episodes the driver renders).

        Renamed from `render_body` at E2 so that name could become the bridge's dispatch
        point above. A model overrides this; nothing calls it directly."""

    # --- Seam 3c: performance (A004) -----------------------------------------

    def reprise_bars(self, *, plan: FormalPlan) -> list[tuple[int, int]]:
        """The repeated spans, as inclusive 1-based bar ranges, in
        performance order. A004: repeats are *performance*, not composition --
        the composed notes (the .note, the checker, the scorer) stay
        each-span-once; only the rendered .mid sounds each listed range
        twice (||: range :||). The default is no repeats, and every model has
        it: the periodic model's override also returns []. That override once
        returned the two binary halves, so the dance was heard ||: A :||: B :||
        -- the audible marker of binary form (genre_pluralism.md S9, retired at
        6d27e2b8) -- until the operator ruled out reprises (2026-07-10; law A004)."""
        return []
