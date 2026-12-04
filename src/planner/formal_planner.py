"""FormalPlan assembler -- brief + subject pair in, validated plan out.

Builds the model-agnostic spine (key_planner -> arc_planner ->
cadence_planner) then hands off to the composition_model strategy
(registry dispatch on brief.composition_model, law A001; see
composition_model/_readme.md):
the model builds its own spans, runs its invariant subset
(planner.plan_invariants), and
builds the harmonic grid over them. Spec: docs/Tier4_Specs/planner.md.
"""

import logging
import random
from fractions import Fraction

from common.domain_part_homes import NO_HOMES
from common.constants import (
    CADENCE_TEMPLATES_PATH,
    MIN_BODY_BARS,
    SEED_CADENCE_VARIANT_SALT,
    SEED_CONTENT_VARIANT_SALT,
    SEED_FORM_JITTER_SALT,
)
from common.constants_phase_bank_arch import ARCH_MIN_BODY_BARS
from close.close_append import close_bars, pad_arc_to, piece_total_bars
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    FormalPlan,
    GeneratedSubjectPair,
    ResolvedBrief,
    Scoring,
)
from common.domain_register import RegisterFrame
from composition_model.ground_variation_form import BODY_BARS_RANGE as GROUND_VARIATION_BODY_RANGE
from composition_model.sectional_itinerary_layout import BODY_BARS_RANGE as ITINERARY_BODY_RANGE
from composition_model.phrase_exchange_plan import BODY_BARS_RANGE as EXCHANGE_BODY_RANGE
from composition_model.manual_pedal_form import BODY_BARS_RANGE as MANUAL_PEDAL_BODY_RANGE
from composition_model import PlanSpans, get_model
from composition_model.base import CompositionModel
# Re-exported for external callers (formal_planner_test), which import the invariant
# validators from formal_planner (their historical home).
from planner.part_home_draw import draw_part_homes
from planner.plan_invariants import (  # noqa: F401
    assert_declared_total_matches_spans,
    validate_cadence_invariants,
    validate_figuration_invariants,
    validate_plan_invariants,
)
from planner import arc_planner
from planner.root_pin import stamp_episode_root_pins, stamp_root_pins
from planner.cadence_final_draw import appended_close_bars, assert_final_span_agrees
from planner.genre_length import GenreLengths, draw_debt_body_bars, load_genre_lengths
from planner.formal_planner_trace import trace_harmonic_grid
from planner.register_frame_draw import draw_frame
from theory.metre import bar_length
from planner.duration_target import duration_body_bars
from tracer import NULL_TRACER, Tracer

_logger: logging.Logger = logging.getLogger(__name__)

# v1_plan ruling 2: one 2-voice invention, ~30-40 bars. 34 sits mid-range.
# (The gesture-audition test genre `full` was evicted from the shipped set to
# tests/fixtures/genres/ in #0133; it was invention-shaped, so its bar geometry
# was invention's.)
# `prelude` was the figuration probe genre (prelude_probe.md, design doc retired at
# 6d27e2b8) and is now a device_schedule genre. Its bar geometry mirrors `invention`
# so a prelude and an invention can be auditioned on the same brief/seed with form as
# the only variable.
# `minuet` is the periodic (binary-form) probe genre (periodic_probe.md, design doc
# retired at 6d27e2b8).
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
    # The duetto's (44, 50) LEFT this table 2026-10-03 for its genre file (`body_bars_range:`, read
    # through `ResolvedBrief.body_bars_range`): an authored length is genre DATA, and a genre that
    # needs one states it there instead of adding an M010 entry here.
}

# Models that do NOT yet derive their length from their spans (S4.2 case (b)). Each
# entry is a debt: it keeps the SEED_FORM_BARS_SALT draw over the mined genre
# distribution (or GENRE_BARS_RANGE where a genre is unmined) until its body_bars
# derivation is authored. Removing an entry is the step that converts it.
#
# Keyed by the composition_model name. A model in NEITHER this set nor the body_bars
# implementers is a hard error -- there is no third state and no default length.
# `prelude_arch` is debt by CONSTRUCTION (vm_migration.md S5.6): the phase bank fixes HEAD,
# GATHER and PEDAL and lets SPIN take the remainder, so a body_bars derivation would have to
# author a spin-circuit count -- a hard-coded musical parameter. Converting it means measuring
# the WTC preludes' own lengths, not picking a number.
_LENGTH_DEBT_MODELS: frozenset[str] = frozenset({"imitative", "periodic", "prelude_arch"})

# Form-default length when a genre declares no tuned override above. This is what
# makes "adding an occasion is a YAML" true (genre_taxonomy.md S8 economics): a new
# occasion over a built Form composes at a form-appropriate length WITHOUT a
# formal_planner edit. The tuned per-genre entries above still override. Periodic
# ranges stay EVEN (the binary midpoint splits two symmetric halves).
_FORM_DEFAULT_MIN_BARS: dict[str, int] = {
    "imitative": 12, "periodic": 8,
    # device_schedule self-sizes via body_bars (sum of the walked devices' spans; the final
    # cadence is APPENDED past it); this floor is the required registry entry, not the sizer.
    "device_schedule": 8,
    # canon (finding #0136) self-sizes via body_bars to a whole number of
    # ground cycles (the ground's period IS the canon distance), so this floor is the
    # required registry entry, not the sizer. Two cycles is the least that is a canon
    # at all: one for the dux alone before the comes enters, one for the comes alone.
    "canon": 8,
    # canon_engine (canon_engine.md, Stage 2) authors body_bars (the widest image delay x
    # cycles), so this floor is the required registry entry, not the sizer.
    "canon_engine": 8,
    # cantus_variation self-sizes via body_bars (its ladder's variations x the tune's length); this floor is the
    # required registry entry, not the sizer.
    "cantus_variation": 8,
    # The arch's floor is DERIVED from its own phase budgets, never authored here.
    "prelude_arch": ARCH_MIN_BODY_BARS,
    # solo_line self-sizes via body_bars: the length is the sum of the sections its line engine's frame
    # draws (the passage engine, violin_prelude.md S11.2). This floor is the required registry entry, not
    # the sizer.
    "solo_line": 8,
    # sectional self-sizes via body_bars: the sum of its drawn sections' own lengths (toccata.md S6d.2). This
    # floor is the required registry entry, not the sizer: 913's free line at the 32nd is 3 bars (S6e.2).
    "sectional": 7,
    "manual_pedal": MANUAL_PEDAL_BODY_RANGE[0],
    "ground_variation": GROUND_VARIATION_BODY_RANGE[0],
    "sectional_itinerary": ITINERARY_BODY_RANGE[0],
    "phrase_exchange": EXCHANGE_BODY_RANGE[0],
}
_FORM_DEFAULT_BARS_RANGE: dict[str, tuple[int, int]] = {
    "imitative": (30, 40), "periodic": (16, 16),
    # device_schedule self-sizes (body_bars); this range is the required
    # registry entry, not the sizer -- the walk's emergent length overrides it.
    "device_schedule": (16, 30),
    # canon self-sizes (body_bars draws 5-7 ground cycles); this range is
    # the required registry entry, not the sizer.
    "canon": (20, 32),
    # canon_engine authors body_bars; this range is the required registry entry, not the sizer.
    "canon_engine": (16, 24),
    # cantus_variation self-sizes (body_bars); this range is the required registry entry, not the sizer.
    "cantus_variation": (16, 48),
    # The arch mirrors the prelude occasion's body range; BWV 846 itself is 35 bars.
    "prelude_arch": (30, 40),
    # solo_line authors body_bars from its line engine's drawn frame; this range is the required
    # registry entry, not the sizer, and only the debt route reads it. Its values are the lengths of the
    # retired weave's cello models (42 and 88 bars; cello_prelude_passage.md S5.5).
    "solo_line": (42, 88),
    # sectional authors body_bars from its drawn sections; this range is the required registry entry, not the
    # sizer. Its values are T2's: a 3-4 bar free line (at the 32nd, S6e.2), a 4-bar Adagio opening (S6d.2) and the
    # drawn Adagio body of 12-22 bars, plus a 3-bar home area where its row ends away (toccata.md S6h.3).
    "sectional": (19, 33),
    "manual_pedal": MANUAL_PEDAL_BODY_RANGE,
    "ground_variation": GROUND_VARIATION_BODY_RANGE,
    "sectional_itinerary": ITINERARY_BODY_RANGE,
    # phrase_exchange authors body_bars from its planned strains (the plan asserts it lies in this range).
    "phrase_exchange": EXCHANGE_BODY_RANGE,
}


def _genre_length_bounds(
    *, genre: str, form: str, authored: tuple[int, int] | None,
) -> tuple[int, tuple[int, int]]:
    """(min_bars, bars_range) for a genre: the range its genre file AUTHORS (`body_bars_range:`,
    *authored*), else the tuned per-genre entry if present, else the Form's default so a new
    occasion needs no formal_planner edit. A genre in both places is refused: one home per length."""
    assert form in _FORM_DEFAULT_MIN_BARS, (
        f"Form {form!r} has no default bar geometry; add it to "
        f"_FORM_DEFAULT_MIN_BARS/_FORM_DEFAULT_BARS_RANGE (a new Form model)."
    )
    assert authored is None or genre not in GENRE_BARS_RANGE, (
        f"{genre}: the genre file authors body_bars_range {authored} and GENRE_BARS_RANGE tunes "
        f"{GENRE_BARS_RANGE.get(genre)}; a length has one home -- delete the table entry")
    min_bars: int = GENRE_MIN_BARS.get(genre, _FORM_DEFAULT_MIN_BARS[form])
    bars_range: tuple[int, int] = authored if authored is not None else GENRE_BARS_RANGE.get(
        genre, _FORM_DEFAULT_BARS_RANGE[form],
    )
    return min_bars, bars_range


def _resolve_body_length(
    *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, genre: str,
    model: CompositionModel, scoring: Scoring,
) -> int:
    """The body length -- exactly one of two length routes, no third state (S4.2a): a model
    derives its own length from its spans (`body_bars`) or is enumerated debt. The final
    cadence's span is drawn here only when the mined route needs it (S4.3b, #0346). Lifted
    verbatim out of `plan` (M008)."""
    # Exactly one of two routes, no third state (S4.2a): a model either derives its own
    # length from its spans (`body_bars`) or is enumerated debt.
    # `type(model).body_bars is not CompositionModel.body_bars` -- NOT hasattr, which is
    # vacuously true for every model because body_bars is abstract ON the base, so
    # `A or True` would make this check decorative (S4.2a).
    derives: bool = type(model).body_bars is not CompositionModel.body_bars
    assert derives or model.name in _LENGTH_DEBT_MODELS, (
        f"{genre}: composition_model {brief.composition_model!r} neither overrides "
        f"body_bars nor appears in _LENGTH_DEBT_MODELS. Author its derivation from its "
        f"own grammar, or enumerate the debt -- there is no third state and no default "
        f"length"
    )
    lengths = load_genre_lengths()
    # Only the MINED route needs the close at length time, because only a mined CDF is a
    # PIECE total (measured over whole Bach movements, closes and all); GENRE_BARS_RANGE is
    # a BODY range, so the authored route needs nothing here. What comes off the mined total
    # is the FINAL cadence's own span -- the close the engine appends -- drawn from the
    # model's request off the final's own seeded stream, so it is known before the body and
    # is the very final the spine then appends (#0346; `plan` asserts the two agree). The
    # S5.3 `ClosePlan` budget is no longer drawn at plan time: both its consumers (this and
    # `--bars` in the driver) now read the final's span.
    mined: bool = (model.name in _LENGTH_DEBT_MODELS and genre in lengths.cdfs
                   and brief.body_bars_range is None)   # an authored genre range is the authority
    final_bars: int | None = (
        appended_close_bars(request=model.final_cadence_request(brief=brief, scoring=scoring),
                            templates_path=CADENCE_TEMPLATES_PATH)
        if mined else None)
    bars: int = model.body_bars(brief=brief) if derives else _draw_body_length(
        brief=brief, model=model, scoring=scoring, final_bars=final_bars, lengths=lengths)
    # The model's OWN floor. A model reserves bars for spans it must carry -- the imitative one
    # needs the exposition, an area per key arrival and the tonic return, all of them multiples
    # of the SUBJECT's length, and at the far point the pile the PAIR's exhibition ledger owes
    # (the O3 fix) -- and neither the mined CDF nor the authored range knows the subject, the
    # pair or the key path. Every model that reserves nothing returns 0, so this is the
    # identity for every other model and for every subject short enough that the floor sits under
    # the range (1- and 2-bar subjects: floor 11-17 against a 30-40 bar draw).
    #
    # This is a FLOOR on the drawn value, which is the honest description: the canonical form
    # would draw from the distribution already restricted to [floor, inf) so the length still
    # varied with the seed instead of pinning to the floor. It is not done here because pinning
    # has a musical consequence that needs the ear, not a refactor (#0495). The floor itself is
    # not a preference that could be relaxed: a body under it cannot have its own key journey
    # allocated at all. It is also NOT sufficient for a subject much longer than the ones the
    # device grammar was mined on -- #0495 has that arithmetic, and it is a ruling, not a bound.
    # It does NOT refuse a subject the genre's authored range cannot house. "An imported subject
    # must be dealt with, regardless" (operator, 2026-09-19): refusing a long subject at IMPORT
    # time was proposed and rejected, and refusing it here is the same refusal moved one seam
    # down. A long subject makes a long piece -- a 4-bar subject is not a 30-bar invention -- so
    # the floor is stated in the log where it binds, and the piece is composed.
    floor: int = model.minimum_body_bars(brief=brief, pair=pair)
    if floor > bars:
        _logger.warning(
            "%s: a %d-bar subject over %s needs %d body bars and the length draw gave %d; "
            "composing at the floor", genre, brief.subject_length_bars,
            "-".join(brief.subject_key_path), floor, bars)
    bars = max(bars, floor)
    # Close-INDEPENDENT, so it stays here. The genre floor is a statement about the
    # length the PIECE will actually have, so it moves to the post-close gate (S4.3
    # step 6).
    assert bars >= model.body_floor(brief=brief), (
        f"{genre}: {model.name} derived a body of {bars} bars, below its body floor "
        f"({model.body_floor(brief=brief)}; the shared MIN_BODY_BARS is {MIN_BODY_BARS})"
    )
    return bars


def _draw_body_length(
    *, brief: ResolvedBrief, model: CompositionModel, scoring: Scoring, final_bars: int | None,
    lengths: GenreLengths,
) -> int:
    """Only the legacy length draw needs a generic bar range."""
    _, bars_range = _genre_length_bounds(
        genre=brief.genre, form=brief.composition_model, authored=brief.body_bars_range)
    if brief.duration_seconds is None:
        return draw_debt_body_bars(genre=brief.genre, seed=brief.seed, final_bars=final_bars,
                                   lengths=lengths, bars_range=bars_range,
                                   authored=brief.body_bars_range is not None)
    close = final_bars if final_bars is not None else appended_close_bars(
        request=model.final_cadence_request(brief=brief, scoring=scoring),
        templates_path=CADENCE_TEMPLATES_PATH)
    target = duration_body_bars(brief=brief, duration=brief.duration_seconds, close_span=close)
    return min(bars_range[1], max(bars_range[0], target))


def _finalize_plan(
    *, genre: str, brief: ResolvedBrief, total_bars: int, bars: int, bl: Fraction, spans: PlanSpans,
    cadences: list[CadenceSpec], arc: DramaturgicArc, scoring: Scoring,
    key_journey: list[tuple[int, str]], tracer: Tracer, register_frame: RegisterFrame | None,
) -> FormalPlan:
    """Assemble the FormalPlan over the appended piece, trace it, and run the S5.10 post-close
    gate (S4.7). Lifted verbatim out of `plan` (M008); no RNG here, so byte-identical."""
    formal_plan: FormalPlan = FormalPlan(
        genre=genre,
        voice_count=brief.voice_count,
        # The PIECE and the BODY (S4.7): the close engine appended `total_bars - body_bars` bars
        # past the declared body, and the post-close gate below compares the two.
        total_bars=total_bars,
        body_bars=bars,
        bar_length=bl,
        entries=spans.entries,
        # The episodes carry their PLANNED home-chord root rule from here on (operator ruling
        # 2026-09-28): the formation's foundation stands on the root of every strong-beat tonic chord
        # (the parts core's K6, S38).
        episodes=stamp_episode_root_pins(episodes=spans.episodes, scoring=scoring),
        cadences=cadences,
        arc=arc,
        harmonic_grid=spans.harmonic_grid,
        canon=spans.canon,
        crossing_exempt_pairs=spans.crossing_exempt_pairs,
        line=spans.line,
        line_grips=spans.line_grips,
        owner_schedule=spans.owner_schedule,
        presence_rests=spans.presence_rests,
        metric_groupings=spans.metric_groupings,
        rotation_owners=spans.rotation_owners,
        ground=spans.ground,
        march_follows_plan=spans.march_follows_plan, episode_idiom=spans.episode_idiom,
        breath_plan=spans.breath_plan,
        break_plan=spans.break_plan,
        register_frame=register_frame,
        coverage_validated=True,
        # The drawn part homes, once per piece on the seed (his R16: stored on the plan, every stage reads them here).
        part_homes=NO_HOMES if scoring.formation is None else draw_part_homes(scoring=scoring, seed=brief.seed),
        # The spun spans carry their PLANNED root-statement rule from here on (#0381): the
        # per-family onset rule the four second-voice families used to re-derive inline, now
        # stamped once, where every model's spans arrive. A non-spun span is untouched.
        figurations=stamp_root_pins(figurations=spans.figurations, scoring=scoring),
        # A model that plans no entries/episodes (the figuration-span and canon Forms)
        # names its key journey nowhere but the grid, so record it for the annotation's
        # Tonal channel; an imitative genre's keys already live in its entries/cadences
        # (leave ()).
        key_areas=(
            tuple(key_journey) if not spans.entries and not spans.episodes else ()
        ),
    )
    tracer.trace_decision(
        "L1 KeyJourney: " + " ".join(f"{k}@{b}" for b, k in key_journey)
    )
    trace_harmonic_grid(
        harmonic_grid=spans.harmonic_grid,
        bar_length=bl,
        tracer=tracer,
    )
    # The post-close gate (S5.10 step 5 / S4.7): the body's spans reach exactly the length the
    # model declared, and the piece is that body plus the range the close engine appended.
    assert_declared_total_matches_spans(
        plan=formal_plan, close_bars=close_bars(body_bars=bars, cadences=cadences))
    return formal_plan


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
    # THE PLANNER PLANS THE BODY over `bars`. The close is the close engine's: each model's spine
    # places the final cadence AT the body's last bar and `close_append` moves it PAST the body
    # (S5.10 as built, unified_close.md Stage 3), so the piece is `bars + final.bars` -- computed
    # below from the appended cadences, never assumed.
    #
    # Resolved HERE rather than 60 lines down: the length routes below dispatch on the
    # model, so it has to exist before them. Same instance either way -- `None` keeps
    # the registry lookup, which is what the docstring above is about.
    model = model if model is not None else get_model(brief.composition_model)
    # The body length and the (conditional) close draw, resolved together (S4.3): exactly one
    # of two length routes, no third state (S4.2a). `close` is drawn only if a consumer needs it.
    bars: int = _resolve_body_length(
        brief=brief, pair=pair, genre=genre, model=model, scoring=scoring)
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
    # and its spans (composition_model/_readme.md; registry dispatch, not a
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
        pair=pair,
        body_bars=bars,
        jitter_rng=jitter_rng,
        arc=arc,
        scoring=scoring,
        metre=brief.metre,
        templates_path=CADENCE_TEMPLATES_PATH,
        inversion_interval=brief.inversion_distances[0],
        cadence_rng=cadence_rng,
        tracer=tracer,
    )
    # The shared-draw gate (#0346): the final the spine appended spans exactly what the model's
    # final_cadence_request draws -- the span `--bars` and the mined route narrowed the piece by.
    assert_final_span_agrees(
        cadences=cadences, request=model.final_cadence_request(brief=brief, scoring=scoring),
        templates_path=CADENCE_TEMPLATES_PATH)
    # Let the model re-place its key arrivals now the spine is known. No model does
    # today (the default and both canon overrides return the journey unchanged; the
    # imitative snap was deleted with fingerprints W1, its arrivals clamped at the draw
    # by `journey_bounds`). Done HERE so the spans and the trace below would both read
    # an aligned journey.
    key_journey = model.align_journey(
        key_journey=key_journey, pair=pair,
        voice_count=brief.voice_count, cadences=cadences,
    )
    # THE CLOSE ENGINE has appended the final (close_append): the piece is the body plus the
    # appended close, and the span builder, the grid and every writer see that total. The arc was
    # planned over the body (S4.3) and is padded over the close with its arrival value.
    total_bars: int = piece_total_bars(body_bars=bars, cadences=cadences)
    arc = pad_arc_to(arc=arc, total_bars=total_bars)
    tracer.trace_decision(
        f"L1 SeedForm: bars={bars} close={total_bars - bars} "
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
    # The piece's REGISTER FRAME (register_authority_specs.md S4.1), drawn BEFORE the spans exist so the
    # span builder can seat against it (S1.0 C8; the register plan drew it after the plan until then).
    # Pure (A005): its own salted axis streams, no trace. Only a genre declaring `register_slice:` draws
    # one; the canon's by-construction band is its own (S4.7).
    register_frame: RegisterFrame | None = (
        draw_frame(scoring=scoring, slice_name=brief.register_slice, total_bars=total_bars, seed=brief.seed)
        if brief.draws_register_frame else None)
    spans: PlanSpans = model.build_spans(
        brief=brief,
        pair=pair,
        scoring=scoring,
        arc=arc,
        cadences=cadences,
        key_journey=key_journey,
        total_bars=total_bars,
        content_rng=content_rng,
        tracer=tracer,
        register_frame=register_frame,
    )

    # A Form that seats its own close re-states the cadences (PlanSpans.cadences): the same ones, at the same bars.
    assert spans.cadences is None or [(c.bar, c.bars) for c in spans.cadences] == [(c.bar, c.bars) for c in cadences], (
        f"{genre}: the model re-stated cadences at {[(c.bar, c.bars) for c in spans.cadences]} for the spine's "
        f"{[(c.bar, c.bars) for c in cadences]}; a re-statement seats a close, it never moves one")
    return _finalize_plan(
        genre=genre, brief=brief, total_bars=total_bars, bars=bars, bl=bl,
        spans=spans, cadences=cadences if spans.cadences is None else spans.cadences, arc=arc, scoring=scoring,
        key_journey=key_journey, tracer=tracer, register_frame=register_frame)
