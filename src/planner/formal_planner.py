"""FormalPlan assembler -- brief + subject pair in, validated plan out.

Builds the model-agnostic spine (key_planner -> arc_planner ->
cadence_planner) then hands off to the composition_model strategy
(registry dispatch on brief.composition_model, genre_pluralism.md S11):
the model builds its own spans, runs its invariant subset
(planner.plan_invariants, mirroring validation/formal_plan.als), and
builds the harmonic grid over them. Spec: docs/Tier4_Specs/planner.md.
"""

import logging
import random
from fractions import Fraction

from common.constants import (
    CADENCE_TEMPLATES_PATH,
    MIN_BODY_BARS,
    SEED_CADENCE_VARIANT_SALT,
    SEED_CONTENT_VARIANT_SALT,
    SEED_FORM_JITTER_SALT,
)
from close.close_length import ClosePlan, plan_close_length
from close.close_shape import load_close_shape
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    FormalPlan,
    GeneratedSubjectPair,
    ResolvedBrief,
    Scoring,
)
from composition_model import PlanSpans, get_model
from composition_model.base import CompositionModel
# Re-exported for external callers and the figuration_test fixtures, which
# import the invariant validators from formal_planner (their historical home).
from planner.plan_invariants import (  # noqa: F401
    validate_cadence_invariants,
    validate_figuration_invariants,
    validate_plan_invariants,
    validate_variation_invariants,
)
from planner import arc_planner
from planner.genre_length import draw_debt_body_bars, load_genre_lengths
from planner.formal_planner_trace import trace_harmonic_grid
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

_logger: logging.Logger = logging.getLogger(__name__)

# v1_plan ruling 2: one 2-voice invention, ~30-40 bars. 34 sits mid-range.
# (The gesture-audition test genre `full` was evicted from the shipped set to
# tests/fixtures/genres/ in #0133; it was invention-shaped, so its bar geometry
# was invention's.)
# `prelude` is the figuration probe genre (prelude_probe.md). Its bar
# geometry mirrors `invention` so a prelude and an invention can be
# auditioned on the same brief/seed with form as the only variable.
# `minuet` is the periodic (binary-form) probe genre (periodic_probe.md).
# Its bar geometry is EVEN so the binary midpoint splits two symmetric
# halves; the range step is 4 (whole 4-bar phrase units), all even.
# THREE ENTRIES, and the ceiling is three. `fugue`, `chaconne`, `fortspinnung` and
# `fantaisie_canon` were deleted with the 2026-08-06 roster cull: M010 forbids code
# hard-coding a genre, and its exemptions (technique names, corpus labels, rejection
# fixtures) reach none of them -- `fortspinnung` is a technique under M009, but it was
# used HERE as a genre key, and that reading governs. Spec sanction exempts nothing
# either: S4.3b already calls this table transitional and shrinking to empty.
# What survives is enumerated M010 debt (#0285), load-bearing until each genre is mined
# or its model authors a `body_bars`; S4.3b's shrink rule deletes each entry then.
# Both tables are read through `.get()` with a Form default below, so an absent genre
# resolves rather than throwing -- which is why the deletion changed no behaviour.
GENRE_MIN_BARS: dict[str, int] = {
    "invention":    12,
    "prelude":      12,
    "minuet":       8,
}
# Seed-drawn BODY bar counts (v1.3 item 1, OD-1 tier 1): the genre's breathing room.
# A BODY range, not a piece range (S4.3b) -- these are authored numbers nobody measured,
# so there is no measurement to contradict, and reading them as body bars is
# length-neutral: the close APPENDS on top as new music rather than being carved out of
# them. Only the MINED distribution is a piece total. `--bars` (brief/CLI) overrides.
GENRE_BARS_RANGE: dict[str, tuple[int, int]] = {
    "invention":    (30, 40),
    "prelude":      (30, 40),
    "minuet":       (16, 16),
}

# Models that do NOT yet derive their length from their spans (S4.2 case (b)). Each
# entry is a debt: it keeps the SEED_FORM_BARS_SALT draw over the mined genre
# distribution (or GENRE_BARS_RANGE where a genre is unmined) until its body_bars
# derivation is authored. Removing an entry is the step that converts it.
#
# Keyed by the LENGTH AUTHORITY, not by the composition_model: `figuration` +
# idiom `fortspinnung` resolves its authority to FortspinnungModel, which derives,
# while `figuration` + `broken_chord` is genuinely debt (S4.2a). An authority in
# NEITHER this set nor the body_bars implementers is a hard error -- there is no
# third state and no default length.
_LENGTH_DEBT_MODELS: frozenset[str] = frozenset({
    "imitative", "periodic", "figuration", "variation", "sectional", "prelude_arch",
    "prelude_derivation", "line_engine",
    # The REGISTRY Form (composition_model/fortspinnung.py), which design v2 says
    # "uses the base resolve_total_bars (honours N)" -- a Form that honours N takes a
    # length, which is what this set is for. `--genre fortspinnung` is UNAFFECTED: it
    # routes through FigurationModel.length_authority to the tower in
    # fortspinnung_model.py, whose body_bars makes `derives` short-circuit before this
    # set is consulted. Two distinct classes share the name `fortspinnung` (#0280).
    "fortspinnung",
})

# Form-default length when a genre declares no tuned override above. This is what
# makes "adding an occasion is a YAML" true (genre_taxonomy.md S8 economics): a new
# occasion over a built Form composes at a form-appropriate length WITHOUT a
# formal_planner edit. The tuned per-genre entries above still override. Periodic
# ranges stay EVEN (the binary midpoint splits two symmetric halves); variation
# ranges are a multiple of the ground length (4) so whole cycles tile the body.
_FORM_DEFAULT_MIN_BARS: dict[str, int] = {
    "imitative": 12, "figuration": 12, "periodic": 8, "variation": 8,
    "sectional": 12, "ritornello": 128,
    # prelude_derivation (BWV 926): the fixed derivation skeleton is 14 body bars +
    # a 2-bar final cadence; 16 is the floor, the default ~32 leaves room to sequence.
    "prelude_derivation": 16,
    # prelude_arch needs room for the phase-bank: HEAD 4 + SPIN (>=4) + GATHER 4 +
    # PEDAL 4 + a 2-bar cadence = 18 minimum; 20 leaves a real spin.
    "prelude_arch": 20,
    # device_schedule self-sizes via resolve_total_bars (sum of the walked devices'
    # spans + the final cadence); this floor is the required registry entry, not the sizer.
    "device_schedule": 8,
    # fortspinnung (design v2): HEAD 4 + WHEEL (>=4) + a ~2-bar cadence = 10 minimum;
    # 16 leaves a real wheel to spin the descending fifths and carrier-swap.
    "fortspinnung": 16,
    # line_engine (line_engine_socket.md): a carrier-swap dialogue over the figuration spine; a
    # prelude-length two-part texture (reuses the figuration geometry).
    "line_engine": 12,
    # canon (finding #0136) self-sizes via resolve_total_bars to a whole number of
    # ground cycles (the ground's period IS the canon distance), so this floor is the
    # required registry entry, not the sizer. Two cycles is the least that is a canon
    # at all: one for the dux alone before the comes enters, one for the comes alone.
    "canon": 8,
}
_FORM_DEFAULT_BARS_RANGE: dict[str, tuple[int, int]] = {
    "imitative": (30, 40), "figuration": (30, 40),
    "periodic": (16, 16), "variation": (32, 32), "sectional": (30, 40),
    # prelude_derivation: a ~36-44-bar derivation chain (operator wants ~40 bars for the
    # generational tree); the model's resolve_total_bars defaults 40 when --bars is absent.
    "prelude_derivation": (36, 44),
    # Ritornello self-sizes via resolve_total_bars (total = 2A + B within the
    # program band); this range is the required registry entry, not the sizer.
    "ritornello": (128, 162),
    # A WTC prelude is a ~30-40-bar arch (form_dossier); the fixed head/pedals frame
    # a spin proportional to the length.
    "prelude_arch": (30, 40),
    # device_schedule self-sizes (resolve_total_bars); this range is the required
    # registry entry, not the sizer -- the walk's emergent length overrides it.
    "device_schedule": (16, 30),
    # fortspinnung is a ~30-40-bar spun arch like its prelude_arch sibling; the fixed
    # head frames a wheel proportional to the length.
    "fortspinnung": (30, 40),
    # line_engine: a ~20-32-bar two-part dialogue (like the figuration prelude it rides).
    "line_engine": (20, 32),
    # canon self-sizes (resolve_total_bars draws 5-7 ground cycles); this range is
    # the required registry entry, not the sizer.
    "canon": (20, 32),
}


def _genre_length_bounds(*, genre: str, form: str) -> tuple[int, tuple[int, int]]:
    """(min_bars, bars_range) for a genre: the tuned per-genre entry if present,
    else the Form's default so a new occasion needs no formal_planner edit."""
    assert form in _FORM_DEFAULT_MIN_BARS, (
        f"Form {form!r} has no default bar geometry; add it to "
        f"_FORM_DEFAULT_MIN_BARS/_FORM_DEFAULT_BARS_RANGE (a new Form model)."
    )
    min_bars: int = GENRE_MIN_BARS.get(genre, _FORM_DEFAULT_MIN_BARS[form])
    bars_range: tuple[int, int] = GENRE_BARS_RANGE.get(
        genre, _FORM_DEFAULT_BARS_RANGE[form],
    )
    return min_bars, bars_range


def plan(
    brief: ResolvedBrief,
    pair: GeneratedSubjectPair | None,
    scoring: Scoring,
    tension_curve: str,
    tracer: Tracer = NULL_TRACER,
    model: CompositionModel | None = None,
) -> FormalPlan:
    """Produce a complete, coverage-validated FormalPlan.

    tension_curve: a named template from tension_curves.yaml -- the
    brief field if present, else the affect's default_tension_curve
    (resolution happens in the driver; this function takes the
    resolved name).

    `model` is the SAME instance the driver is composing with. It used to be
    looked up here a second time, which was invisible while every model was a
    stateless registry singleton -- two lookups of a stateless object are
    interchangeable. It stops being invisible the moment a model carries an
    injected dependency: the driver's instance would generate the pair and
    render the body while a REGISTRY instance silently planned the spans, so a
    dependency injected at the edge reached two of the three seams and was
    discarded by the one in between. None keeps the registry lookup.
    """
    genre: str = brief.genre
    min_bars: int
    bars_range: tuple[int, int]
    min_bars, bars_range = _genre_length_bounds(
        genre=genre, form=brief.composition_model)
    # THE PLANNER PLANS THE BODY. It does not plan the close: the close engine reads
    # the body's REALISED tail and appends, and realised notes do not exist until the
    # renderer has run (S4.3).
    #
    # Resolved HERE rather than 60 lines down: the length routes below dispatch on the
    # model, so it has to exist before them. Same instance either way -- `None` keeps
    # the registry lookup, which is what the docstring above is about.
    model = model if model is not None else get_model(brief.composition_model)
    # Exactly one of two routes, no third state (S4.2a): the length AUTHORITY, which
    # is the (model, idiom) pair rather than the model, either derives its own length
    # or is enumerated debt.
    authority = model.length_authority(brief=brief)
    # The model's OWN name, never a type-keyed registry lookup: `fortspinnung_model.py`
    # and `fortspinnung.py` define DIFFERENT classes of the same name, so a
    # `dict[type, str]` misses on the delegate and silently falls back to the
    # composition_model -- which is in the debt set, quietly restoring the very
    # regression S4.2a exists to prevent.
    authority_name: str = authority.name
    # `type(authority).body_bars is not CompositionModel.body_bars` -- NOT hasattr,
    # which is vacuously true for every model because body_bars is abstract ON the
    # base, so `A or True` would make this check decorative (S4.2a).
    derives: bool = type(authority).body_bars is not CompositionModel.body_bars
    assert derives or authority_name in _LENGTH_DEBT_MODELS, (
        f"{genre}: composition_model {brief.composition_model!r} with idiom "
        f"{brief.idiom!r} resolves its length authority to {authority_name!r}, which "
        f"neither overrides body_bars nor appears in _LENGTH_DEBT_MODELS. Author its "
        f"derivation from its own grammar, or enumerate the debt -- there is no third "
        f"state and no default length"
    )
    # The close length is drawn here ONLY when something at plan time consumes it, and
    # there are exactly two such consumers: `--bars` subtracts it (S4.4, in the driver)
    # and the debt draw subtracts it from the mined PIECE total (S4.3b step 3). A model
    # that declares its own body length and got no `--bars` needs nothing from the
    # close -- drawing one anyway would be eager evaluation of a step-3 artefact on
    # every plan in the tree, which is what made `close_shape.yaml` a hard dependency
    # of planning at all. When it is not drawn here, S5.10 step 3 draws it: one
    # function, two possible call sites, seeded, so the close is the same either way.
    lengths = load_genre_lengths()
    # Narrower than "any debt model": only the MINED route subtracts the close, because
    # only a mined CDF is a PIECE total (measured over whole Bach movements, closes and
    # all). GENRE_BARS_RANGE is a BODY range, so the authored route needs nothing here --
    # which is what keeps `invention`, `minuet` and `chaconne` composing while
    # `close_shape.yaml` is unmineable (S4.3 step 2, finding #0283).
    needs_close: bool = brief.schedule_bars is not None or (
        authority_name in _LENGTH_DEBT_MODELS and genre in lengths.cdfs)
    close: ClosePlan | None = (
        plan_close_length(seed=brief.seed, shape=load_close_shape())
        if needs_close else None)
    if derives:
        bars: int = authority.body_bars(brief=brief)
    else:
        bars = draw_debt_body_bars(
            genre=genre, seed=brief.seed, close=close, lengths=lengths,
            bars_range=bars_range)
    # Close-INDEPENDENT, so it stays here. The genre floor is a statement about the
    # length the PIECE will actually have, so it moves to the post-close gate (S4.3
    # step 6): under a conditional draw `close.span_bars` is unknown at plan time for
    # exactly the models that skip it.
    assert bars >= MIN_BODY_BARS, (
        f"{genre}: {authority_name} derived a body of {bars} bars, below "
        f"MIN_BODY_BARS ({MIN_BODY_BARS})"
    )
    # No pinned-geometry branch survives, so the key-arrival jitter is unconditional:
    # a pinned length no longer silently disables it.
    jitter_rng: random.Random = random.Random(brief.seed + SEED_FORM_JITTER_SALT)
    if len(scoring.assignments) != brief.voice_count:
        raise ValueError(
            f"scoring has {len(scoring.assignments)} assignments for "
            f"{brief.voice_count} voices"
        )

    arc: DramaturgicArc = arc_planner.plan_arc(
        total_bars=bars,
        curve_name=tension_curve,
        scoring=scoring,
    )
    # The Form-axis grammar owns its spine (the key journey + cadence plan)
    # and its spans (genre_pluralism.md S11; registry dispatch, not a
    # branch). The default spine is the shared allocate+plan_cadences; the
    # periodic model overrides it for binary I->V || V->I motion.
    assert model.name == brief.composition_model, (
        f"planner was handed a {model.name!r} model but the brief asks for "
        f"{brief.composition_model!r}; the override replaces the registry lookup, it "
        f"does not reinterpret the brief")
    # The cadence variant stream (A005: RNG in the planner). Seeded from the
    # brief so a piece's cadence choices are reproducible, and salted so the
    # stream is decorrelated from the form draws. Pinned bars or seed-form
    # both get a live cadence stream -- the variety is independent of seed-form.
    cadence_rng: random.Random = random.Random(brief.seed + SEED_CADENCE_VARIANT_SALT)
    key_journey: list[tuple[int, str]]
    cadences: list[CadenceSpec]
    key_journey, cadences = model.plan_spine(
        brief=brief,
        total_bars=bars,
        jitter_rng=jitter_rng,
        arc=arc,
        scoring=scoring,
        metre=brief.metre,
        templates_path=CADENCE_TEMPLATES_PATH,
        inversion_interval=brief.inversion_distances[0],
        cadence_rng=cadence_rng,
        tracer=tracer,
    )
    # Let the model re-place its key arrivals now the spine is known (the imitative
    # model snaps them onto development-entry starts so nothing straddles a key
    # change; the default is a no-op). Done HERE so the spans and the trace below
    # both read the aligned journey.
    key_journey = model.align_journey(
        key_journey=key_journey, pair=pair,
        voice_count=brief.voice_count, cadences=cadences,
    )
    tracer.trace_decision(
        f"L1 SeedForm: bars={bars} "
        f"journey={'-'.join(brief.subject_key_path)} "
        f"jitter={'on' if jitter_rng is not None else 'off'}"
    )
    bl: Fraction = bar_length(metre=brief.metre)

    # The surface-content variety stream (A005: RNG in the planner), salted to
    # decorrelate it from the form and cadence streams. The periodic model draws
    # its per-piece gait melody variant from this; other models ignore it.
    content_rng: random.Random = random.Random(
        brief.seed + SEED_CONTENT_VARIANT_SALT
    )
    spans: PlanSpans = model.build_spans(
        brief=brief,
        pair=pair,
        scoring=scoring,
        arc=arc,
        cadences=cadences,
        key_journey=key_journey,
        total_bars=bars,
        content_rng=content_rng,
        tracer=tracer,
    )

    formal_plan: FormalPlan = FormalPlan(
        genre=genre,
        voice_count=brief.voice_count,
        # Equal at plan time: the plan is the BODY's. The close engine extends `total_bars`
        # and leaves `body_bars` alone (S5.10 step 4), which is what makes the two
        # comparable at the post-close gate.
        total_bars=bars,
        body_bars=bars,
        close_plan=close,
        bar_length=bl,
        entries=spans.entries,
        episodes=spans.episodes,
        cadences=cadences,
        arc=arc,
        harmonic_grid=spans.harmonic_grid,
        coverage_validated=True,
        figurations=spans.figurations,
        # A figuration/tour genre carries its modulating journey inside its tower
        # (entries/episodes empty), so record it for the annotation's Tonal channel;
        # an imitative genre's keys already live in its entries/cadences (leave ()).
        key_areas=(
            tuple(key_journey) if not spans.entries and not spans.episodes else ()
        ),
    )
    tracer.trace_decision(
        f"L1 KeyJourney: " + " ".join(f"{k}@{b}" for b, k in key_journey)
    )
    trace_harmonic_grid(
        harmonic_grid=spans.harmonic_grid,
        bar_length=bl,
        tracer=tracer,
    )
    return formal_plan
